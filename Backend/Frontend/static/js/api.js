const configuredApiBase = window.BLOOD_DONATION_CONFIG?.apiBaseUrl;

if (!configuredApiBase) {
  throw new Error('Set apiBaseUrl in static/js/config.js before loading the frontend.');
}

const apiBase = configuredApiBase.replace(/\/+$/, '');

export async function getApiData(endpoint, params = {}) {
  const url = new URL(`${apiBase}/${endpoint.replace(/^\/+/, '')}`);

  for (const [key, value] of Object.entries(params)) {
    if (value) {
      url.searchParams.set(key, value);
    }
  }

  const response = await fetch(url, {
    headers: { Accept: 'application/json' },
  });

  if (!response.ok) {
    throw new Error(`Django API returned ${response.status}. Please try again later.`);
  }

  return response.json();
}

export function setStatus(element, message, state = '') {
  element.textContent = message;
  element.classList.toggle('is-error', state === 'error');
  element.classList.toggle('is-success', state === 'success');
}

export function makeElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined && text !== null && text !== '') element.textContent = text;
  return element;
}

export function makePhoneLink(phone, label = phone) {
  const link = makeElement('a', 'text-link', label);
  const safeNumber = String(phone).replace(/[^\d+]/g, '');
  link.href = `tel:${safeNumber}`;
  return link;
}
