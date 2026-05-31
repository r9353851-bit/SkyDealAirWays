const crypto = require("crypto");
const Booking = require("../models/Booking");
const Payment = require("../models/Payment");

// ─────────────────────────────────────────────
//  Helpers
// ─────────────────────────────────────────────

const CLICK_SECRET_KEY = process.env.CLICK_SECRET_KEY;
const CLICK_SERVICE_ID = process.env.CLICK_SERVICE_ID;
const CLICK_MERCHANT_ID = process.env.CLICK_MERCHANT_ID;

const PAYME_KEY = process.env.PAYME_KEY; // кассовый ключ

// ─────────────────────────────────────────────
//  CLICK
// ─────────────────────────────────────────────

/**
 * Click шлёт два запроса:
 *  action=0  → PREPARE  (проверить заказ)
 *  action=1  → COMPLETE (подтвердить оплату)
 */
exports.clickPrepare = async (req, res) => {
  try {
    const {
      click_trans_id,
      service_id,
      click_paydoc_id,
      merchant_trans_id, // наш booking_id
      amount,
      action,
      error,
      error_note,
      sign_time,
      sign_string,
    } = req.body;

    // 1. Проверяем подпись
    const mySign = crypto
      .createHash("md5")
      .update(
        `${click_trans_id}${service_id}${CLICK_SECRET_KEY}${merchant_trans_id}${amount}${action}${sign_time}`
      )
      .digest("hex");

    if (mySign !== sign_string) {
      return res.json({ error: -1, error_note: "SIGN CHECK FAILED!" });
    }

    // 2. Ищем бронирование
    const booking = await Booking.findById(merchant_trans_id);
    if (!booking) {
      return res.json({ error: -5, error_note: "Booking not found" });
    }

    // 3. Проверяем сумму (Click присылает в тийинах × 100, сравниваем в сумах)
    if (Math.abs(booking.totalPrice - parseFloat(amount)) > 0.01) {
      return res.json({ error: -2, error_note: "Incorrect parameter amount" });
    }

    // 4. Уже оплачено?
    if (booking.paymentStatus === "paid") {
      return res.json({ error: -4, error_note: "Already paid" });
    }

    // 5. Всё хорошо — отвечаем на PREPARE
    if (parseInt(action) === 0) {
      return res.json({
        error: 0,
        error_note: "Success",
        click_trans_id,
        merchant_trans_id,
        merchant_prepare_id: booking._id.toString(),
      });
    }

    // 6. COMPLETE
    if (parseInt(action) === 1) {
      if (parseInt(error) < 0) {
        // Click отменил транзакцию
        await Booking.findByIdAndUpdate(merchant_trans_id, {
          paymentStatus: "failed",
        });
        return res.json({ error: 0, error_note: "Success" });
      }

      // Сохраняем платёж
      await Payment.create({
        booking: booking._id,
        provider: "click",
        transactionId: click_trans_id,
        amount: booking.totalPrice,
        status: "paid",
        paidAt: new Date(),
      });

      await Booking.findByIdAndUpdate(merchant_trans_id, {
        paymentStatus: "paid",
        status: "confirmed",
      });

      return res.json({
        error: 0,
        error_note: "Success",
        click_trans_id,
        merchant_trans_id,
        merchant_confirm_id: booking._id.toString(),
      });
    }

    return res.json({ error: -3, error_note: "Action not found" });
  } catch (err) {
    console.error("Click error:", err);
    res.json({ error: -9, error_note: "Internal server error" });
  }
};

// ─────────────────────────────────────────────
//  PAYME (Paycom) — JSON-RPC 2.0
// ─────────────────────────────────────────────

// Коды ошибок Payme
const PaymeError = {
  InvalidAmount: { code: -31001, message: "Incorrect amount" },
  OrderNotFound: { code: -31050, message: "Order not found" },
  OrderAlreadyPaid: { code: -31099, message: "Order already paid" },
  TransactionNotFound: { code: -31003, message: "Transaction not found" },
  TransactionAlreadyCancelled: {
    code: -31007,
    message: "Transaction already cancelled",
  },
  UnableCancelTransaction: {
    code: -31008,
    message: "Unable to cancel completed transaction",
  },
  Unauthorized: { code: -32504, message: "Unauthorized" },
};

// Payme присылает Basic Auth — проверяем ключ
function checkPaymeAuth(req) {
  const auth = req.headers["authorization"] || "";
  const base64 = auth.replace("Basic ", "");
  const decoded = Buffer.from(base64, "base64").toString("utf8");
  const [, password] = decoded.split(":");
  return password === PAYME_KEY;
}

function paymeReply(res, id, result) {
  return res.json({ jsonrpc: "2.0", id, result });
}

function paymeError(res, id, error) {
  return res.json({ jsonrpc: "2.0", id, error });
}

// Единая точка входа для всех методов Payme
exports.paymeHandler = async (req, res) => {
  const { id, method, params } = req.body;

  // Авторизация
  if (!checkPaymeAuth(req)) {
    return paymeError(res, id, PaymeError.Unauthorized);
  }

  switch (method) {
    case "CheckPerformTransaction":
      return checkPerformTransaction(req, res, id, params);
    case "CreateTransaction":
      return createTransaction(req, res, id, params);
    case "PerformTransaction":
      return performTransaction(req, res, id, params);
    case "CancelTransaction":
      return cancelTransaction(req, res, id, params);
    case "CheckTransaction":
      return checkTransaction(req, res, id, params);
    case "GetStatement":
      return getStatement(req, res, id, params);
    default:
      return paymeError(res, id, { code: -32601, message: "Method not found" });
  }
};

// 1. Проверить — можно ли принять платёж
async function checkPerformTransaction(req, res, id, params) {
  try {
    const bookingId = params.account?.booking_id;
    const booking = await Booking.findById(bookingId);

    if (!booking) return paymeError(res, id, PaymeError.OrderNotFound);

    // amount приходит в тийинах (1 сум = 100 тийин)
    const amountInSum = params.amount / 100;
    if (Math.abs(booking.totalPrice - amountInSum) > 0.01) {
      return paymeError(res, id, PaymeError.InvalidAmount);
    }

    if (booking.paymentStatus === "paid") {
      return paymeError(res, id, PaymeError.OrderAlreadyPaid);
    }

    return paymeReply(res, id, { allow: true });
  } catch (err) {
    console.error("Payme CheckPerformTransaction:", err);
    return paymeError(res, id, { code: -31099, message: err.message });
  }
}

// 2. Создать транзакцию
async function createTransaction(req, res, id, params) {
  try {
    const bookingId = params.account?.booking_id;
    const booking = await Booking.findById(bookingId);

    if (!booking) return paymeError(res, id, PaymeError.OrderNotFound);

    const amountInSum = params.amount / 100;
    if (Math.abs(booking.totalPrice - amountInSum) > 0.01) {
      return paymeError(res, id, PaymeError.InvalidAmount);
    }

    // Уже есть такая транзакция?
    let payment = await Payment.findOne({ transactionId: params.id });

    if (payment) {
      if (payment.status === "cancelled") {
        return paymeError(res, id, PaymeError.TransactionAlreadyCancelled);
      }
      return paymeReply(res, id, {
        create_time: payment.createdAt.getTime(),
        transaction: payment._id.toString(),
        state: 1,
      });
    }

    // Создаём новую транзакцию
    payment = await Payment.create({
      booking: booking._id,
      provider: "payme",
      transactionId: params.id,
      amount: amountInSum,
      status: "pending",
      paymeCreateTime: params.time,
    });

    return paymeReply(res, id, {
      create_time: payment.createdAt.getTime(),
      transaction: payment._id.toString(),
      state: 1,
    });
  } catch (err) {
    console.error("Payme CreateTransaction:", err);
    return paymeError(res, id, { code: -31099, message: err.message });
  }
}

// 3. Выполнить транзакцию (деньги списаны)
async function performTransaction(req, res, id, params) {
  try {
    const payment = await Payment.findOne({ transactionId: params.id });
    if (!payment) return paymeError(res, id, PaymeError.TransactionNotFound);

    if (payment.status === "paid") {
      return paymeReply(res, id, {
        transaction: payment._id.toString(),
        perform_time: payment.paidAt.getTime(),
        state: 2,
      });
    }

    if (payment.status === "cancelled") {
      return paymeError(res, id, PaymeError.TransactionAlreadyCancelled);
    }

    // Проводим платёж
    payment.status = "paid";
    payment.paidAt = new Date();
    await payment.save();

    await Booking.findByIdAndUpdate(payment.booking, {
      paymentStatus: "paid",
      status: "confirmed",
    });

    return paymeReply(res, id, {
      transaction: payment._id.toString(),
      perform_time: payment.paidAt.getTime(),
      state: 2,
    });
  } catch (err) {
    console.error("Payme PerformTransaction:", err);
    return paymeError(res, id, { code: -31099, message: err.message });
  }
}

// 4. Отменить транзакцию
async function cancelTransaction(req, res, id, params) {
  try {
    const payment = await Payment.findOne({ transactionId: params.id });
    if (!payment) return paymeError(res, id, PaymeError.TransactionNotFound);

    if (payment.status === "paid") {
      return paymeError(res, id, PaymeError.UnableCancelTransaction);
    }

    payment.status = "cancelled";
    payment.cancelReason = params.reason;
    payment.cancelledAt = new Date();
    await payment.save();

    await Booking.findByIdAndUpdate(payment.booking, {
      paymentStatus: "failed",
    });

    return paymeReply(res, id, {
      transaction: payment._id.toString(),
      cancel_time: payment.cancelledAt.getTime(),
      state: -1,
    });
  } catch (err) {
    console.error("Payme CancelTransaction:", err);
    return paymeError(res, id, { code: -31099, message: err.message });
  }
}

// 5. Проверить статус транзакции
async function checkTransaction(req, res, id, params) {
  try {
    const payment = await Payment.findOne({ transactionId: params.id });
    if (!payment) return paymeError(res, id, PaymeError.TransactionNotFound);

    const stateMap = { pending: 1, paid: 2, cancelled: -1 };

    return paymeReply(res, id, {
      create_time: payment.createdAt.getTime(),
      perform_time: payment.paidAt ? payment.paidAt.getTime() : 0,
      cancel_time: payment.cancelledAt ? payment.cancelledAt.getTime() : 0,
      transaction: payment._id.toString(),
      state: stateMap[payment.status] ?? -1,
      reason: payment.cancelReason ?? null,
    });
  } catch (err) {
    console.error("Payme CheckTransaction:", err);
    return paymeError(res, id, { code: -31099, message: err.message });
  }
}

// 6. Получить список транзакций за период
async function getStatement(req, res, id, params) {
  try {
    const payments = await Payment.find({
      provider: "payme",
      createdAt: {
        $gte: new Date(params.from),
        $lte: new Date(params.to),
      },
    }).populate("booking");

    const stateMap = { pending: 1, paid: 2, cancelled: -1 };

    const transactions = payments.map((p) => ({
      id: p.transactionId,
      time: p.paymeCreateTime,
      amount: p.amount * 100, // обратно в тийины
      account: { booking_id: p.booking?._id.toString() },
      create_time: p.createdAt.getTime(),
      perform_time: p.paidAt ? p.paidAt.getTime() : 0,
      cancel_time: p.cancelledAt ? p.cancelledAt.getTime() : 0,
      transaction: p._id.toString(),
      state: stateMap[p.status] ?? -1,
      reason: p.cancelReason ?? null,
    }));

    return paymeReply(res, id, { transactions });
  } catch (err) {
    console.error("Payme GetStatement:", err);
    return paymeError(res, id, { code: -31099, message: err.message });
  }
}

// ─────────────────────────────────────────────
//  Генерация ссылки на оплату (для фронтенда)
// ─────────────────────────────────────────────

exports.getPaymentUrl = async (req, res) => {
  try {
    const { bookingId, provider } = req.body;

    const booking = await Booking.findById(bookingId);
    if (!booking) {
      return res.status(404).json({ message: "Booking not found" });
    }

    let url = "";
    const amountInTiyin = Math.round(booking.totalPrice * 100);

    if (provider === "click") {
      url =
        `https://my.click.uz/services/pay?service_id=${CLICK_SERVICE_ID}` +
        `&merchant_id=${CLICK_MERCHANT_ID}` +
        `&amount=${booking.totalPrice}` +
        `&transaction_param=${bookingId}` +
        `&return_url=${process.env.FRONTEND_URL}/payment/success`;
    } else if (provider === "payme") {
      const raw = `m=${process.env.PAYME_MERCHANT_ID};ac.booking_id=${bookingId};a=${amountInTiyin}`;
      const encoded = Buffer.from(raw).toString("base64");
      url = `https://checkout.paycom.uz/${encoded}`;
    } else {
      return res.status(400).json({ message: "Unknown provider" });
    }

    res.json({ url });
  } catch (err) {
    console.error("getPaymentUrl:", err);
    res.status(500).json({ message: "Server error" });
  }
};