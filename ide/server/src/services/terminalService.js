const { exec } = require('child_process');

class TerminalService {
    async executeCommand(command) {
        return new Promise((resolve, reject) => {
            exec(command, (error, stdout, stderr) => {
                resolve({
                    stdout,
                    stderr,
                    error: error ? error.message : null
                });
            });
        });
    }

    async getAdbDevices() {
        return new Promise((resolve, reject) => {
            exec('adb devices', (error, stdout, stderr) => {
                if (error) {
                    return reject({ error: error.message, stderr });
                }

                const lines = stdout.trim().split('\n');
                const devices = lines
                    .slice(1)
                    .filter(line => line.trim() !== '')
                    .map(line => {
                        const [id, status] = line.split(/\s+/);
                        return { id, status };
                    });

                resolve(devices);
            });
        });
    }
}

module.exports = new TerminalService();
