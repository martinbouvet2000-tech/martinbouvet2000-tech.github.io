// Founder OS org chart, as drawn in the hero. One character per agent:
// "1" = active, "0" = designed but switched off. The first one leads the section.
// Update this file when the company changes: every count on the site is computed from it.
export const checked = '2026-12-23';
export const sections = [
  { id: 'patron', cols: 2, agents: '1', en: 'Chief', fr: 'Patron' },
  { id: 'business', cols: 3, agents: '111110000', en: 'Business', fr: 'Business' },
  { id: 'school', cols: 2, agents: '110000', en: 'School', fr: 'École' },
  { id: 'studio', cols: 2, agents: '11111', en: 'Design', fr: 'Studio' },
  { id: 'documents', cols: 1, agents: '111', en: 'Documents', fr: 'Documents' },
  { id: 'arsenal', cols: 3, agents: '000000000', en: 'Research', fr: 'Arsenal' },
  { id: 'tooling', cols: 2, agents: '0000', en: 'Tooling', fr: 'Outils' },
  { id: 'knowledge', cols: 1, agents: '00', en: 'Notes', fr: 'Savoir' },
  { id: 'projects', cols: 1, agents: '00', en: 'Projects', fr: 'Projets' },
  { id: 'operations', cols: 1, agents: '00', en: 'Finance', fr: 'Gestion' },
  { id: 'doctor', cols: 1, agents: '1', en: 'Doctor', fr: 'Médecin' },
];
const all = sections.map((s) => s.agents).join('');
export const total = all.length;
export const active = all.replaceAll('0', '').length;
