document.querySelectorAll('[data-status-filter]').forEach(function (segment) {
  const filterName = segment.dataset.statusFilter;
  const rows = document.querySelectorAll('[data-status-row]');

  segment.querySelectorAll('button[data-status]').forEach(function (button) {
    button.addEventListener('click', function () {
      const selectedStatus = button.dataset.status;
      segment.querySelectorAll('button[data-status]').forEach(function (item) {
        item.classList.toggle('is-active', item === button);
      });
      rows.forEach(function (row) {
        if (row.closest('.section-panel').querySelector('[data-status-filter]')?.dataset.statusFilter !== filterName) {
          return;
        }
        row.hidden = selectedStatus !== 'all' && row.dataset.statusRow !== selectedStatus;
      });
    });
  });
});
document.querySelectorAll('form').forEach((form) => {
  form.addEventListener('submit', () => {
    const button = form.querySelector('button[type="submit"], button:not([type])');
    if (button) button.disabled = true;
  });
});

const taglineTrack = document.querySelector('.proof-track');
const taglineItem = taglineTrack?.querySelector('.proof-kicker');
if (taglineTrack && taglineItem) {
  while (taglineTrack.children.length < 10) {
    const clone = taglineItem.cloneNode(true);
    clone.setAttribute('aria-hidden', 'true');
    taglineTrack.appendChild(clone);
  }
}

const scrollRevealGroups = document.querySelectorAll(
  '.home-hero, .quick-actions, .stats-strip, .about-section, .blood-groups, .emergency-section, .donor-section, .about-showcase, .about-mission, .about-highlights, .about-impact, .about-main-hero, .blood-compatibility, .about-story-panel, .donation-intro, .donation-objectives, .impact-story-panel'
);

const scrollRevealPairs = [
  { section: '.home-hero', copy: '.row > .col-lg-7', visual: '.row > .col-lg-5', copySide: 'left', visualSide: 'right' },
  { section: '.about-section', copy: '.row > .col-lg-6:first-child', visual: '.network-board', copySide: 'left', visualSide: 'right' },
  { section: '.donor-section', copy: '.row > .col-lg-7', visual: '.donor-art', copySide: 'right', visualSide: 'left' },
  { section: '.about-main-hero', copy: '.simple-hero-copy', visual: '.about-visual', copySide: 'left', visualSide: 'right' },
  { section: '.about-story-panel', copy: '.row > .col-lg-6:first-child', visual: '.story-visual-panel', copySide: 'left', visualSide: 'right' },
  { section: '.impact-story-panel', copy: '.impact-copy', visual: '.impact-visual-wrap', copySide: 'left', visualSide: 'right' }
];

const scrollRevealUnits = [
  '.quick-actions .action-card',
  '.quick-actions .action-buttons > *',
  '.stats-strip .stat-item',
  '.blood-groups .blood-type',
  '.blood-compatibility .blood-type-guide',
  '.donation-intro .donation-intro-copy',
  '.donation-objectives .objective-item'
];

const bloodGuideMotionUnits = [
  ['.blood-compatibility-heading > div', 'left', 0],
  ['.blood-compatibility-heading > p', 'right', 100],
  ['.blood-compatibility-note', 'center', 180],
  ['.blood-compatibility-actions > *', 'center', 260]
];

if (scrollRevealGroups.length) {
  document.body.classList.add('scroll-motion-ready');
  scrollRevealGroups.forEach((group) => group.classList.add('scroll-reveal'));
  scrollRevealPairs.forEach(({ section, copy, visual, copySide, visualSide }) => {
    const group = document.querySelector(section);
    const copyElement = group?.querySelector(copy);
    const visualElement = group?.querySelector(visual);
    copyElement?.classList.add('scroll-reveal-item', `scroll-reveal-from-${copySide}`);
    visualElement?.classList.add('scroll-reveal-item', `scroll-reveal-from-${visualSide}`);
    copyElement?.style.setProperty('--scroll-reveal-delay', '0ms');
    visualElement?.style.setProperty('--scroll-reveal-delay', '120ms');
  });

  scrollRevealUnits.forEach((selector) => {
    const units = document.querySelectorAll(selector);
    units.forEach((unit, index) => {
      if (unit.closest('.scroll-reveal-item')) return;

      const isActionCard = unit.matches('.action-card');
      const direction = isActionCard
        ? index === 0 ? 'left' : index === units.length - 1 ? 'right' : 'center'
        : 'center';
      unit.classList.add('scroll-reveal-item', `scroll-reveal-from-${direction}`);
      unit.style.setProperty('--scroll-reveal-delay', `${Math.min(index, 5) * 80}ms`);
    });
  });

  bloodGuideMotionUnits.forEach(([selector, direction, delay]) => {
    document.querySelectorAll(selector).forEach((unit) => {
      unit.classList.add('scroll-reveal-item', `scroll-reveal-from-${direction}`);
      unit.style.setProperty('--scroll-reveal-delay', `${delay}ms`);
    });
  });

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion || !('IntersectionObserver' in window)) {
    scrollRevealGroups.forEach((group) => group.classList.add('is-visible'));
  } else {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.14, rootMargin: '0px 0px -8% 0px' });

    scrollRevealGroups.forEach((group) => revealObserver.observe(group));
  }
}

const statNumbers = document.querySelectorAll('.stats-strip [data-count]');

const showStatNumber = (element, duration = 1200) => {
  const target = Number(element.dataset.count);
  if (!Number.isFinite(target)) return;

  const startTime = performance.now();
  const update = (currentTime) => {
    const progress = Math.min((currentTime - startTime) / duration, 1);
    const easedProgress = 1 - Math.pow(1 - progress, 3);
    element.textContent = Math.round(target * easedProgress).toLocaleString();
    if (progress < 1) window.requestAnimationFrame(update);
  };

  window.requestAnimationFrame(update);
};

if (statNumbers.length) {
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const animateStats = () => statNumbers.forEach((element, index) => {
    window.setTimeout(() => showStatNumber(element), index * 120);
  });

  if (prefersReducedMotion || !('IntersectionObserver' in window)) {
    statNumbers.forEach((element) => {
      element.textContent = Number(element.dataset.count).toLocaleString();
    });
  } else {
    const statsObserver = new IntersectionObserver((entries, observer) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      animateStats();
      observer.disconnect();
    }, { threshold: 0.35 });
    statsObserver.observe(statNumbers[0].closest('.stats-strip'));
  }
}

const liveStatElements = document.querySelectorAll('[data-stat]');
const liveStatsUrl = document.body.dataset.liveStatsUrl;

if (liveStatElements.length && liveStatsUrl) {
  const refreshLiveStats = async () => {
    if (document.hidden) return;

    try {
      const response = await fetch(liveStatsUrl, { cache: 'no-store' });
      if (!response.ok) return;
      const stats = await response.json();

      liveStatElements.forEach((element) => {
        const value = stats[element.dataset.stat];
        if (Number.isFinite(value)) {
          element.textContent = value.toLocaleString();
          if (element.dataset.count !== undefined) element.dataset.count = value;
        }
      });
    } catch {
      // Keep the last successful count if the network is temporarily unavailable.
    }
  };

  window.setInterval(refreshLiveStats, 30000);
  document.addEventListener('visibilitychange', refreshLiveStats);
}

const bloodMatchRows = document.querySelector('#blood-match-rows');

if (bloodMatchRows?.dataset.liveUrl) {
  let refreshingBloodMatches = false;

  const refreshBloodMatches = async () => {
    if (document.hidden || refreshingBloodMatches) return;
    refreshingBloodMatches = true;

    try {
      const response = await fetch(bloodMatchRows.dataset.liveUrl, { cache: 'no-store' });
      if (!response.ok) return;
      const data = await response.json();
      bloodMatchRows.innerHTML = data.html;

      const recordCount = document.querySelector('#admin-table-record-count');
      if (recordCount) {
        recordCount.textContent = `${data.count} record${data.count === 1 ? '' : 's'}`;
      }
    } catch {
      // Keep the last successful matches if the network is temporarily unavailable.
    } finally {
      refreshingBloodMatches = false;
    }
  };

  window.setInterval(refreshBloodMatches, 30000);
  document.addEventListener('visibilitychange', refreshBloodMatches);
}

document.querySelectorAll('input[type="password"]').forEach((input) => {
  const wrapper = document.createElement('span');
  wrapper.className = 'password-field';
  input.parentNode.insertBefore(wrapper, input);
  wrapper.appendChild(input);

  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'password-toggle';
  toggle.setAttribute('aria-label', 'Show password');
  toggle.textContent = '👁';
  toggle.addEventListener('click', () => {
    const showing = input.type === 'text';
    input.type = showing ? 'password' : 'text';
    toggle.setAttribute('aria-label', showing ? 'Show password' : 'Hide password');
  });
  wrapper.appendChild(toggle);
});

const menuToggle = document.querySelector('.menu-toggle');
const topNav = document.querySelector('.top-nav');

if (menuToggle && topNav) {
  menuToggle.addEventListener('click', () => {
    const isOpen = topNav.classList.toggle('menu-open');
    menuToggle.setAttribute('aria-expanded', String(isOpen));
  });
}

const districtSearch = document.querySelector('#districtSearch');
const districtItems = document.querySelectorAll('#districtList .district-option');
const districtEmpty = document.querySelector('#districtEmpty');
const districtStatus = document.querySelector('#districtStatus');
const districtDetail = document.querySelector('#districtDetail');
const selectedDistrict = document.querySelector('#selectedDistrict');
const selectedDonorCount = document.querySelector('#selectedDonorCount');
const selectedRequestCount = document.querySelector('#selectedRequestCount');

if (districtSearch && districtItems.length) {
  const showDistrictDetails = (item) => {
    districtItems.forEach((district) => district.classList.remove('is-selected'));
    item.classList.add('is-selected');
    districtSearch.value = item.dataset.label;
    if (selectedDistrict) selectedDistrict.textContent = item.dataset.label;
    if (selectedDonorCount) selectedDonorCount.textContent = item.dataset.donors || '0';
    if (selectedRequestCount) selectedRequestCount.textContent = item.dataset.requests || '0';
    if (districtDetail) districtDetail.hidden = false;
  };

  const updateDistrictResults = () => {
    const query = districtSearch.value.trim().toLowerCase();
    let visibleCount = 0;
    districtItems.forEach((item) => {
      const matches = !query || item.textContent.trim().toLowerCase().includes(query);
      item.hidden = !matches;
      if (matches) visibleCount += 1;
    });
    if (districtEmpty) districtEmpty.hidden = visibleCount !== 0;
    if (districtStatus) {
      districtStatus.textContent = query
        ? `Showing ${visibleCount} matching district${visibleCount === 1 ? '' : 's'}`
        : `Showing ${districtItems.length} districts`;
    }
    if (districtDetail && query === '') districtDetail.hidden = true;
  };

  districtSearch.addEventListener('input', () => {
    if (districtDetail) districtDetail.hidden = true;
    updateDistrictResults();
  });
  districtItems.forEach((item) => {
    item.addEventListener('click', () => showDistrictDetails(item));
    item.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        showDistrictDetails(item);
      }
    });
  });
  updateDistrictResults();
}
