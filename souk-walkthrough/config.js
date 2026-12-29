/* Edit this file to change wording, links and what each floor opens. */
window.SOUK_CONFIG = {
  bookUrl: 'https://thesoukpk.com/contact-us/',
  enquireUrl: function (home, floor) { return 'https://wa.me/923300874823?text=' + encodeURIComponent('Assalam o alaikum, I am interested in a ' + home + ' on the ' + floor + ' at The Souk.'); },
  homes: {
    bed2:   { name: 'Two Bed Apartment', short: '2 Bed', area: 876, line: 'Two bedrooms on either side of a shared ensuite, with an open lounge, dining and kitchen behind them and a balcony along the whole front.' },
    bed1:   { name: 'One Bed Apartment', short: '1 Bed', area: 678, line: 'The lounge opens straight onto the balcony, dining and kitchen sit behind it, and the bedroom has its own light and its own bath.' },
    studio: { name: 'Studio Apartment', short: 'Studio', area: 481, line: 'One bright room for living and sleeping, with a separate kitchen, a full bath and a balcony.' }
  },
  /* top to bottom. y0,y1 = height in metres on the tower; homes = apartments that open in 3D; count = how many of each on that floor (leave out if not final) */
  floors: [
    { id: 'R',  tag: 'R',  name: 'Rooftop',      title: 'Sky Garden', y0: 35.9, y1: 40.2, img: 'img/aerial.jpg', text: 'An open-air garden above the city, with a sky lounge, an infinity pool, an event lawn and private cabanas.', list: ['Infinity pool and sun deck', 'Sky lounge and restaurant', 'Event lawn', 'Open-air screen', 'BBQ pods and cabanas'] },
    { id: '8',  tag: '8',  name: '8th Floor',    title: 'Penthouses & The Souk Club', y0: 32.4, y1: 35.9, img: 'img/club.jpg', text: 'Six penthouses share this level with the members’ club.', list: ['The Majlis', 'Wellness Centre and Hammam', 'The Arcade', 'The Boardroom', 'The Café', 'The Hall'] },
    { id: '7',  tag: '7',  name: '7th Floor',    title: 'Sky Residences', count: { bed1: 23, studio: 9 }, y0: 28.9, y1: 32.4, homes: ['bed1', 'studio'] },
    { id: '6',  tag: '6',  name: '6th Floor',    title: 'Sky Residences', count: { bed1: 23, studio: 9 }, y0: 25.4, y1: 28.9, homes: ['bed1', 'studio'] },
    { id: '5',  tag: '5',  name: '5th Floor',    title: 'Service Apartments', y0: 21.9, y1: 25.4, homes: ['bed1', 'studio'] },
    { id: '4',  tag: '4',  name: '4th Floor',    title: 'Courtyard Residences', count: { bed2: 15, bed1: 3, studio: 4 }, y0: 18.4, y1: 21.9, homes: ['bed2', 'bed1', 'studio'] },
    { id: '3',  tag: '3',  name: '3rd Floor',    title: 'Courtyard Residences', count: { bed2: 15, bed1: 3, studio: 4 }, y0: 14.9, y1: 18.4, homes: ['bed2', 'bed1', 'studio'] },
    { id: '2',  tag: '2',  name: '2nd Floor',    title: 'Food Court & Kids’ Play', y0: 11.4, y1: 14.9, img: 'img/foodcourt.jpg', text: 'Dining for the whole family around the atrium, with a children’s play area on the same level.', list: ['Food court', 'Kids’ play area', 'Atrium views'] },
    { id: '1',  tag: '1',  name: '1st Floor',    title: 'Retail', y0: 8.2, y1: 11.4, img: 'img/atrium.jpg', text: 'Shops arranged around the central atrium.', list: ['104 shops'] },
    { id: 'M',  tag: 'M',  name: 'Mezzanine',    title: 'Retail', y0: 4, y1: 8.2, img: 'img/atrium.jpg', text: 'A second gallery of shops overlooking the ground floor.', list: ['104 shops'] },
    { id: 'G',  tag: 'G',  name: 'Ground Floor', title: 'Grand Retail Arcade', y0: 0, y1: 4, img: 'img/street.jpg', text: 'Shopfronts and café terraces facing the garden.', list: ['86 shops', 'Café terraces', 'Garden and water features'] }
  ]
};
