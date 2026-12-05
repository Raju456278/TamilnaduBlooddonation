import { getApiData, setStatus } from './api.js';

const status = document.querySelector('#stats-status');
const statElements = document.querySelectorAll('[data-stat]');

async function loadStats() {
  try {
    const stats = await getApiData('stats/');

    for (const element of statElements) {
      const value = stats[element.dataset.stat];
      element.textContent = Number.isFinite(value) ? value.toLocaleString() : '0';
    }
    setStatus(status, 'Live community statistics', 'success');
  } catch (error) {
    setStatus(status, `Could not load live statistics. ${error.message}`, 'error');
  }
}

loadStats();
