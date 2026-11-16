document.addEventListener('DOMContentLoaded', () => {
  const districtSelect = document.getElementById('id_district');
  const talukaSelect = document.getElementById('id_taluka');
  if (!districtSelect || !talukaSelect) return;

  let districtTalukas = {};
  try {
    districtTalukas = JSON.parse(districtSelect.dataset.talukaMap || '{}');
  } catch {
    return;
  }

  const updateTalukas = () => {
    const currentTaluka = talukaSelect.value;
    const options = districtTalukas[districtSelect.value] || [];

    talukaSelect.replaceChildren(new Option('Select Taluka', ''));
    options.forEach((taluka) => {
      const option = new Option(taluka, taluka);
      option.selected = taluka === currentTaluka;
      talukaSelect.add(option);
    });
  };

  districtSelect.addEventListener('change', updateTalukas);
  updateTalukas();
});