// The main website's menu and footer (newlookbusinessae.com), copied here so the blog wears the same header and footer.
// If the website's menu or footer changes, change it here too. The blog reads nothing from the website while it builds.
import { salonSite } from './site';

const page = (path: string) => `${salonSite}${path}`;

/** The menu across the top on a laptop, in the website's order. "Blog" is added after these and leads to the blog's own home page. */
export const menu = [
  { name: 'Us', href: page('/about') },
  { name: 'Services', href: page('/services') },
  { name: 'Masterclass', href: page('/workshops') },
  { name: 'Partners', href: page('/projects') },
  { name: 'Patron', href: page('/clients') },
  { name: 'Acknowledgements', href: page('/testimonials') },
  { name: 'Contact', href: page('/contact') },
  { name: 'Features', href: page('/press') },
];

/** The menu behind the three-lines button on a phone or tablet: the website's phone menu, which also has Team. */
export const phoneMenu = [...menu.slice(0, 4), { name: 'Team', href: page('/team') }, ...menu.slice(4)];

export const footer = {
  byline: 'by New Look 1973 Gents Salon LLC',
  about: [
    "New Look Business is a premium barbershop and men's grooming salon in Umm Al Sheif, Dubai. Since 1973 we've built our name on precision haircuts, beard sculpting, colour and advanced hair solutions — including hair systems, hair units and scalp micropigmentation.",
    'Alongside our salon, we partner with companies across Dubai to keep their people looking sharp. From television anchors, journalists and media professionals to corporate teams, hospitality staff and client-facing employees, we deliver refined, camera-ready grooming with complete discretion — on screen, on stage, and in the boardroom.',
    'Open daily, 11am–10pm. By appointment.',
  ],
  quickLinks: [
    { name: 'Us', href: page('/about') },
    { name: 'Masterclass', href: page('/workshops') },
    { name: 'Partnership', href: page('/partnership') },
    { name: 'Patron', href: page('/clients') },
    { name: 'Team', href: page('/team') },
    { name: 'Blog', href: '' }, // the blog's own home page, in the reader's language
    { name: 'Acknowledgements', href: page('/testimonials') },
  ],
  services: ['On-Camera Grooming', 'Continuity Styling', 'Executive Styling', 'Event & Live Coverage Support', 'Emergency Response'],
  phone: '+971 56 441 2920',
  email: 'info@newlookbusinessae.com',
  place: 'Dubai, UAE',
  industries: ["Men's Grooming", 'Gents Salon', "Men's Salon", 'Barber Shop', 'Dubai Salons', 'Dubai Barbers', 'Grooming In Dubai'],
  rights: 'New Look 1973 Gents Salon LLC. All rights reserved.',
  small: [
    { name: 'Partnership', href: page('/partnership') },
    { name: 'Privacy Policy', href: page('/privacy-policy') },
    { name: 'Terms & Conditions', href: page('/terms-and-conditions') },
    { name: 'Contact', href: page('/contact') },
  ],
};
