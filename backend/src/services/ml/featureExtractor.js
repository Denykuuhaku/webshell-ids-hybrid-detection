// featureExtractor.js
// Tugasnya: mengekstrak 3 fitur statistik dari konten file PHP
// untuk digunakan sebagai input ke model Machine Learning

const { scanContent } = require("../signature/signatureScanner");

function calculateShannonEntropy(content) {
  if (content.length === 0) return 0;

  const frequencyMap = {};
  for (let i = 0; i < content.length; i++) {
    const char = content[i];
    frequencyMap[char] = (frequencyMap[char] || 0) + 1;
  }

  const totalLength = content.length;
  let entropy = 0;

  for (const char in frequencyMap) {
    const probability = frequencyMap[char] / totalLength;
    entropy -= probability * Math.log2(probability);
  }

  return entropy;
}

function extractFeatures(fileContent) {
  const signatureResult = scanContent(fileContent);
  const dangerousFunctionCount = signatureResult.totalDangerousFunctions;
  const fileLength = fileContent.length;
  const entropy = calculateShannonEntropy(fileContent);

  return {
    dangerousFunctionCount,
    fileLength,
    entropy: parseFloat(entropy.toFixed(4)),
  };
}

module.exports = {
  calculateShannonEntropy,
  extractFeatures,
};
