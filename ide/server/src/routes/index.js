const express = require('express');
const router = express.Router();
const terminalController = require('../controllers/terminalController');

router.post('/terminal', terminalController.executeCommand);
router.get('/devices', terminalController.getDevices);

module.exports = router;
