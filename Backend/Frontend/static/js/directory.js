import { getApiData, makeElement, makePhoneLink, setStatus } from './api.js';

const definitions = {
  donors: {
    endpoint: 'donors/',
    districtGroup: 'donors',
    singular: 'donor',
    render(item) {
      const card = makeElement('article', 'data-card donor-card');
      const top = makeElement('div', 'card-topline');
      top.append(makeElement('span', 'blood-badge', item.blood_group));
      top.append(makeElement('span', 'availability-badge', 'Available'));
      card.append(top);
      card.append(makeElement('h2', 'card-title', item.name));
      card.append(makeElement('p', 'card-detail', `${item.age} years old`));
      card.append(makeElement('p', 'card-location', item.district_name));
      return card;
    },
  },
  requests: {
    endpoint: 'requests/',
    districtGroup: 'requests',
    singular: 'open request',
    render(item) {
      const card = makeElement('article', 'data-card request-card');
      const top = makeElement('div', 'card-topline');
      top.append(makeElement('span', 'blood-badge', item.blood_group));
      const priority = String(item.priority || 'normal');
      top.append(makeElement('span', `priority-badge priority-${priority}`, priority));
      card.append(top);
      card.append(makeElement('h2', 'card-title', item.patient_name));
      card.append(makeElement('p', 'card-detail', `${item.units} unit${item.units === 1 ? '' : 's'} needed`));
      card.append(makeElement('p', 'card-location', `${item.hospital} - ${item.district_name}${item.taluka ? `, ${item.taluka}` : ''}`));
      card.append(makeElement('p', 'card-detail', `Needed by ${item.needed_by}`));
      if (item.notes) card.append(makeElement('p', 'card-notes', item.notes));
      const contact = makeElement('p', 'card-contact');
      contact.append(makePhoneLink(item.contact_phone, `Call ${item.contact_phone}`));
      card.append(contact);
      return card;
    },
  },
  'blood-banks': {
    endpoint: 'blood-banks/',
    districtGroup: 'blood_banks',
    singular: 'approved centre',
    render(item) {
      const card = makeElement('article', 'data-card centre-card');
      card.append(makeElement('span', 'centre-badge', item.centre_type_name || 'Approved centre'));
      card.append(makeElement('h2', 'card-title', item.name));
      card.append(makeElement('p', 'card-location', item.district_name));
      if (item.address) card.append(makeElement('p', 'card-detail', item.address));
      if (item.phone) {
        const contact = makeElement('p', 'card-contact');
        contact.append(makePhoneLink(item.phone));
        card.append(contact);
      }
      return card;
    },
  },
};

const directoryName = document.body.dataset.directory;
const definition = definitions[directoryName];
const form = document.querySelector('#directory-filters');
const resultsElement = document.querySelector('[data-results]');
const resultsCount = document.querySelector('[data-results-count]');
const status = document.querySelector('[data-filter-status]');
const districtSelect = document.querySelector('[data-district-filter]');

function renderResults(items) {
  resultsElement.replaceChildren();

  if (items.length === 0) {
    resultsElement.append(makeElement('p', 'empty-state', `No ${definition.singular}s found for these filters.`));
    resultsCount.textContent = '0 results';
    return;
  }

  for (const item of items) {
    resultsElement.append(definition.render(item));
  }
  resultsCount.textContent = `${items.length} ${items.length === 1 ? 'result' : 'results'}`;
}

async function loadDistricts() {
  const districtData = await getApiData('districts/');
  const districts = districtData[definition.districtGroup] || [];

  for (const district of districts) {
    const option = makeElement('option', '', district.label);
    option.value = district.value;
    districtSelect.append(option);
  }
}

async function loadResults() {
  setStatus(status, 'Loading results...');
  resultsCount.textContent = '';
  resultsElement.replaceChildren();

  const filters = Object.fromEntries(new FormData(form).entries());

  try {
    const items = await getApiData(definition.endpoint, filters);
    renderResults(items);
    setStatus(status, '');
  } catch (error) {
    resultsElement.replaceChildren();
    resultsCount.textContent = '';
    setStatus(status, error.message, 'error');
  }
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  loadResults();
});

form.addEventListener('reset', () => {
  window.setTimeout(loadResults, 0);
});

try {
  if (definition && districtSelect) {
    await loadDistricts();
  }
} catch (error) {
  setStatus(status, `District filters could not be loaded. ${error.message}`, 'error');
}

if (definition) {
  loadResults();
}
