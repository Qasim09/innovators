/* Edit this file to change wording, links and what each floor opens. */
window.SOUK_CONFIG = {
  bookUrl: 'https://thesoukpk.com/contact-us/',
  enquireUrl: function (home, floor) { return 'https://wa.me/923300874823?text=' + encodeURIComponent('Assalam o alaikum, I am interested in a ' + home + ' on the ' + floor + ' at The Souk.'); },
  /* live inventory: the published sheet behind thesoukpk.com/inventory, checked again every so many seconds. plan = part, % of the price, number of payments */
  stock: {
    csv: 'https://docs.google.com/spreadsheets/d/e/2PACX-1vSJOBrSlslNwYVWgcCGnmL0_Y05t8htVT_7no7iVWcY6IFmyxFIkcDH7barWkyNTLdPt7AYvw6Qenzi/pub?gid=371070900&single=true&output=csv',
    page: 'https://thesoukpk.com/inventory/', every: 60,
    plan: [['Booking', 10, 1], ['Confirmation', 10, 1], ['Monthly', 30, 50], ['Half yearly', 40, 10], ['Possession', 10, 1]]
  },
  homes: {
    bed2:   { name: 'Two Bed Apartment', short: '2 Bed', area: 876, line: 'Two bedrooms on either side of a shared ensuite, with an open lounge, dining and kitchen behind them and a balcony along the whole front.' },
    bed1:   { name: 'One Bed Apartment', short: '1 Bed', area: 678, line: 'The lounge opens straight onto the balcony, dining and kitchen sit behind it, and the bedroom has its own light and its own bath.' },
    studio: { name: 'Studio Apartment', short: 'Studio', area: 481, line: 'One bright room for living and sleeping, with a separate kitchen, a full bath and a balcony.' }
  },
  /* unit number: [type, sq ft, terrace sq ft], as printed on the V7 floor plan sheets. Shop numbers and areas are in data/f_g.js, f_m.js and f_1.js */
  full: ['34', '67', '5', '8', 'g', '1', 'm', 'r'],      // floors built room by room in 3D: 'Step inside' opens the exact apartment
  inside: { '34': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22], '67': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32], '8': [1, 2, 3, 4, 5, 6], '5': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47]},      // apartments ready to walk through; the others open a show home of the same type
  units: {
    '34': { 1: ['bed2', 989], 2: ['studio', 415], 3: ['bed2', 1071], 4: ['bed2', 1184], 5: ['studio', 533], 6: ['studio', 698], 7: ['bed2', 973], 8: ['bed2', 1020], 9: ['studio', 499], 10: ['bed1', 741], 11: ['bed2', 1132], 12: ['bed2', 1017], 13: ['bed2', 1371], 14: ['bed2', 1092], 15: ['bed2', 1297], 16: ['bed2', 1359], 17: ['bed2', 1086], 18: ['bed2', 931], 19: ['bed1', 668], 20: ['bed1', 739], 21: ['bed2', 932], 22: ['bed2', 1085] },
    '5': { 1: ['studio', 310.5], 2: ['studio', 301], 3: ['studio', 250], 4: ['studio', 250], 5: ['studio', 263.5], 6: ['studio', 254.5], 7: ['studio', 237], 8: ['studio', 294], 9: ['studio', 388.5], 10: ['studio', 242], 11: ['studio', 260], 12: ['studio', 283], 13: ['studio', 321], 14: ['studio', 370], 15: ['studio', 327], 16: ['studio', 330.5], 17: ['studio', 388], 18: ['studio', 332], 19: ['studio', 310.5], 20: ['studio', 318], 21: ['studio', 425], 22: ['studio', 291], 23: ['studio', 369], 24: ['studio', 258], 25: ['studio', 252], 26: ['studio', 292], 27: ['studio', 247], 28: ['studio', 265], 29: ['studio', 386], 30: ['studio', 356], 31: ['studio', 302], 32: ['studio', 275], 33: ['studio', 325], 34: ['studio', 301], 35: ['studio', 433], 36: ['studio', 322], 37: ['studio', 398], 38: ['studio', 287], 39: ['studio', 223], 40: ['studio', 477], 41: ['studio', 215], 42: ['studio', 258.5], 43: ['studio', 251.5], 44: ['studio', 318], 45: ['studio', 365], 46: ['studio', 454], 47: ['studio', 319.5] },
    '67': { 1: ['bed1', 740], 2: ['bed1', 664], 3: ['bed1', 794], 4: ['bed1', 708], 5: ['bed1', 868], 6: ['studio', 533], 7: ['studio', 698], 8: ['bed1', 709], 9: ['bed1', 706], 10: ['studio', 451], 11: ['studio', 406], 12: ['studio', 499], 13: ['bed1', 741], 14: ['bed1', 785], 15: ['bed1', 746], 16: ['bed1', 808], 17: ['studio', 542], 18: ['studio', 583], 19: ['bed1', 847], 20: ['studio', 477], 21: ['studio', 441], 22: ['bed1', 919], 23: ['bed1', 785], 24: ['bed1', 703], 25: ['bed1', 670], 26: ['bed1', 739], 27: ['bed1', 668], 28: ['bed1', 666], 29: ['bed1', 703], 30: ['bed1', 782], 31: ['bed1', 912], 32: ['bed1', 952] },
    '8': { 1: ['bed2', 1014, 943], 2: ['bed2', 895.5, 906], 3: ['bed2', 738, 675], 4: ['bed2', 857, 743], 5: ['bed2', 1157, 1078], 6: ['bed2', 933.5, 340] }
  },
  /* top to bottom. y0,y1 = height in metres on the tower; plan = which floor plan sheet it shows (data/f_<plan>.js); homes = show homes that open from a direct link */
  floors: [
    { id: 'R',  tag: 'R',  name: 'Rooftop',      title: 'Sky Garden', walk: 'r', y0: 35.9, y1: 40.2, img: 'img/aerial.jpg', text: 'An open-air garden above the city, with a sky lounge, an infinity pool, an event lawn and private cabanas.', list: ['Infinity pool and sun deck', 'Sky lounge and restaurant', 'Event lawn', 'Open-air screen', 'BBQ pods and cabanas'] },
    { id: '8',  tag: '8',  name: '8th Floor',    title: 'Penthouses', penthouse: true, y0: 32.4, y1: 35.9, plan: '8', homes: ['bed2'], text: 'Six two bed penthouses with their own terraces around the open courtyard, and a canopied event terrace of 5,517 sq ft.' },
    { id: '7',  tag: '7',  name: '7th Floor',    title: 'Sky Residences', y0: 28.9, y1: 32.4, plan: '67', homes: ['bed1', 'studio'] },
    { id: '6',  tag: '6',  name: '6th Floor',    title: 'Sky Residences', y0: 25.4, y1: 28.9, plan: '67', homes: ['bed1', 'studio'] },
    { id: '5',  tag: '5',  name: '5th Floor',    title: 'Service Apartments', y0: 21.9, y1: 25.4, plan: '5', homes: ['studio'] },
    { id: '4',  tag: '4',  name: '4th Floor',    title: 'Courtyard Residences', y0: 18.4, y1: 21.9, plan: '34', homes: ['bed2', 'bed1', 'studio'] },
    { id: '3',  tag: '3',  name: '3rd Floor',    title: 'Courtyard Residences', y0: 14.9, y1: 18.4, plan: '34', homes: ['bed2', 'bed1', 'studio'], text: 'The open courtyard starts here, 81 by 44 feet, and rises to the sky.' },
    { id: '2',  tag: '2',  name: '2nd Floor',    title: 'Food Court & Kids’ Play', y0: 11.4, y1: 14.9, plan: '2', text: 'Dining, play and fitness around the atrium.', list: ['PKR 55,000 per sq ft, from 50 sq ft', 'Food stalls, 10 by 15 feet each', 'Sitting area around the atrium', 'Kids’ play area, 98 by 43 feet', 'Gym, 5,160 sq ft', 'Prayer area'] },
    { id: '1',  tag: '1',  name: '1st Floor',    title: 'Retail', y0: 8.2, y1: 11.4, plan: '1' },
    { id: 'M',  tag: 'M',  name: 'Mezzanine',    title: 'Retail', y0: 4, y1: 8.2, plan: 'm' },
    { id: 'G',  tag: 'G',  name: 'Ground Floor', title: 'Grand Retail Arcade', y0: 0, y1: 4, plan: 'g', text: 'The main entrance and lobby face New Islamabad Airport Road.' },
    { id: 'LG', tag: 'LG', name: 'Lower Ground', title: 'Halls & Atrium', y0: -4, y1: 0, plan: 'lg', text: 'Open halls around the foot of the atrium.', list: ['PKR 50,000 per sq ft, from 50 sq ft', 'Atrium, 54 by 28 feet', 'Covered area 21,090 sq ft', 'Steps down from the front'] },
    { id: 'B1', tag: 'B1', name: 'Basement 1',   title: 'Parking', y0: -7.5, y1: -4, plan: 'b1', list: ['61 cars', 'Covered area 27,992 sq ft'] },
    { id: 'B2', tag: 'B2', name: 'Basement 2',   title: 'Parking', y0: -11, y1: -7.5, plan: 'b2', list: ['70 cars', 'Covered area 27,992 sq ft'] }
  ]
};
