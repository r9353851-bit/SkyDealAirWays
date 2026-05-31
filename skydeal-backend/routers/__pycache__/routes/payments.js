const express = require("express");
const router = express.Router();
const {
  clickPrepare,
  paymeHandler,
  getPaymentUrl,
} = require("../controllers/paymentController");
const { protect } = require("../middleware/auth");

// Получить ссылку на оплату (требует авторизации)
router.post("/url", protect, getPaymentUrl);

// Webhook от Click (без авторизации — Click сам подписывает запросы)
router.post("/click/webhook", clickPrepare);

// Webhook от Payme (без авторизации — Payme использует Basic Auth внутри)
router.post("/payme/webhook", paymeHandler);

module.exports = router;