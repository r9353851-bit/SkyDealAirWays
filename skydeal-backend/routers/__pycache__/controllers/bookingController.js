const { v4: uuidv4 } = require('uuid');
const pool = require('../config/database');

exports.createBooking = async (req, res) => {
    const client = await pool.connect();
    
    try {
        await client.query('BEGIN');
        
        const { flightId, passengers } = req.body;
        const userId = req.user.userId;
        
        // Проверка доступности мест
        const flight = await client.query(
            'SELECT * FROM flights WHERE id = $1 FOR UPDATE',
            [flightId]
        );
        
        if (flight.rows.length === 0) {
            throw new Error('Рейс не найден');
        }
        
        if (flight.rows[0].available_seats < passengers.length) {
            throw new Error('Недостаточно мест');
        }
        
        // Создание бронирования
        const bookingRef = uuidv4().substr(0, 8).toUpperCase();
        const totalPrice = flight.rows[0].price * passengers.length;
        const expiresAt = new Date(Date.now() + 15 * 60 * 1000); // 15 минут на оплату
        
        const booking = await client.query(
            `INSERT INTO bookings (user_id, flight_id, booking_reference, total_price, passenger_count, expires_at)
             VALUES ($1, $2, $3, $4, $5, $6) RETURNING *`,
            [userId, flightId, bookingRef, totalPrice, passengers.length, expiresAt]
        );
        
        // Добавление пассажиров
        for (const passenger of passengers) {
            await client.query(
                `INSERT INTO passengers (booking_id, first_name, last_name, passport_number, birth_date)
                 VALUES ($1, $2, $3, $4, $5)`,
                [booking.rows[0].id, passenger.firstName, passenger.lastName, passenger.passport, passenger.birthDate]
            );
        }
        
        // Блокировка мест (временное уменьшение)
        await client.query(
            'UPDATE flights SET available_seats = available_seats - $1 WHERE id = $2',
            [passengers.length, flightId]
        );
        
        await client.query('COMMIT');
        
        res.status(201).json({
            bookingId: booking.rows[0].id,
            reference: bookingRef,
            totalPrice,
            expiresAt,
            status: 'pending_payment'
        });
        
    } catch (error) {
        await client.query('ROLLBACK');
        res.status(400).json({ error: error.message });
    } finally {
        client.release();
    }
};