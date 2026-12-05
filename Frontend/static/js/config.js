const isLocalDevelopment = ['localhost', '127.0.0.1'].includes(window.location.hostname);

window.BLOOD_DONATION_CONFIG = {
  apiBaseUrl: isLocalDevelopment
    ? 'http://127.0.0.1:8000/api/v1'
    : 'https://tamilnadu-blooddonation-ten.vercel.app/api/v1',
};
