const pool = require('../config/database');

exports.searchFlights = async (req, res) => {
    try {
        const { from, to, date, passengers = 1 } = req.query;
        
        if (!from || !to || !date) {
            return res.status(400).json({ error: 'Не все параметры указаны' });
        }

        const result = await pool.query(
            `SELECT * FROM flights 
             WHERE departure_city = $1 
             AND arrival_city = $2 
             AND DATE(departure_time) = $3
             AND available_seats >= $4
             AND status = 'active'
             ORDER BY price ASC`,
            [from, to, date, passengers]
        );

        res.json(result.rows);
    } catch (error) {
        res.status(500).json({ error: 'Ошибка поиска' });
    }
};

exports.getFlightDetails = async (req, res) => {
    try {
        const { id } = req.params;
        const result = await pool.query('SELECT * FROM flights WHERE id = $1', [id]);
        
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Рейс не найден' });
        }
        
        res.json(result.rows[0]);
    } catch (error) {
        res.status(500).json({ error: 'Ошибка сервера' });
    }
};