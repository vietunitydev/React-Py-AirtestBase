const terminalService = require('../services/terminalService');

const executeCommand = async (req, res) => {
    const { command } = req.body;
    if (!command) {
        return res.status(400).json({ error: 'Command is required' });
    }

    try {
        const result = await terminalService.executeCommand(command);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
};

const getDevices = async (req, res) => {
    try {
        const devices = await terminalService.getAdbDevices();
        res.json({ devices });
    } catch (error) {
        res.status(500).json(error);
    }
};

module.exports = {
    executeCommand,
    getDevices
};
