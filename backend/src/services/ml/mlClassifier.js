const { spawn } = require("child_process");
const path = require("path");

const PREDICT_SCRIPT = path.join(__dirname, "predict.py");

function classifyWithML(dangerousFunctionCount, fileLength, entropy) {
  return new Promise((resolve, reject) => {
    const pythonProcess = spawn("python3", [
      PREDICT_SCRIPT,
      String(dangerousFunctionCount),
      String(fileLength),
      String(entropy),
    ]);

    let outputData = "";
    let errorData  = "";

    pythonProcess.stdout.on("data", (data) => {
      outputData += data.toString();
    });

    pythonProcess.stderr.on("data", (data) => {
      errorData += data.toString();
    });

    pythonProcess.on("close", (exitCode) => {
      if (exitCode !== 0) {
        return reject(new Error(`Python error (exit ${exitCode}): ${errorData}`));
      }
      try {
        const result = JSON.parse(outputData.trim());
        resolve(result);
      } catch (parseError) {
        reject(new Error(`Gagal parse output Python: ${outputData}`));
      }
    });

    pythonProcess.on("error", (err) => {
      reject(new Error(`Gagal menjalankan Python: ${err.message}`));
    });
  });
}

module.exports = { classifyWithML };
