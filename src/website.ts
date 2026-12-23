// The main website's menu and footer (newlookbusinessae.com), so the blog wears the same header and footer.
//
// 1. What the website keeps in its database comes from src/data/website.json: the names in the menu, the company
//    text, the phone, email and address, and the switches that show or hide menu items. tools/sync_website.py reads
//    them from the website and saves them there. The publish step runs it before every build, so nothing here needs
//    a hand when those change.
// 2. What is written in the website's own code is written below as well: which pages the menu and the footer hold
//    and in what order, the Services and Industries lists, the small links at the bottom. When the website's code
//    stops agreeing with these, tools/sync_website.py prints a NOTE that names the difference.
import live from './data/website.json';
import { salonSite } from './site';

const page = (path: string) => `${salonSite}${path}`;
const texts: Record<string, string> = live.texts;
const show: Record<string, boolean> = live.show;
/** A text as the website shows it: the value in its database, or else the one written in its code (the second word here). */
const say = (key: string, written: string) => texts[key] || written;

/** The name beside the logo, and the small line under it in the header. */
export const brand = {
  name: say('header.site_name', 'New Look Business'),
  line: say('header.tagline', 'by New Look 1973 Gents Salon LLC'),
};

/**
 * The website's menu, in its order, the same on a laptop and behind the three-lines button on a phone.
 * The website's settings switch some items on and off. "Blog" is added after these and leads to the blog's own home page.
 */
export const menu = [
  show.about && { name: say('header.nav_about', 'Us'), href: page('/about') },
  { name: say('header.nav_services', 'Services'), href: page('/services') },
  show.workshops && { name: say('header.nav_workshops', 'Masterclass'), href: page('/workshops') },
  show.projects && { name: say('header.nav_projects', 'Partners'), href: page('/projects') },
  show.team && { name: say('header.nav_team', 'Team'), href: page('/team') },
  show.clients && { name: say('header.nav_clients', 'Patron'), href: page('/clients') },
  show.testimonials && { name: say('header.nav_testimonials', 'Acknowledgements'), href: page('/testimonials') },
  show.contact && { name: say('header.nav_contact', 'Contact'), href: page('/contact') },
  { name: say('header.nav_press', 'Features'), href: page('/press') },
].filter((item): item is { name: string; href: string } => Boolean(item));

export const footer = {
  byline: 'by New Look 1973 Gents Salon LLC',
  // One paragraph per blank line.
  about: say(
    'footer.company_description',
    "New Look Business is a premium barbershop and men's grooming salon in Umm Al Sheif, Dubai. Since 1973 we've built our name on precision haircuts, beard sculpting, colour and advanced hair solutions — including hair systems, hair units and scalp micropigmentation.\n\nAlongside our salon, we partner with companies across Dubai to keep their people looking sharp. From television anchors, journalists and media professionals to corporate teams, hospitality staff and client-facing employees, we deliver refined, camera-ready grooming with complete discretion — on screen, on stage, and in the boardroom.\n\nOpen daily, 11am–10pm. By appointment.",
  ).split(/\n\s*\n/),
  quickLinksTitle: say('footer.quick_links_title', 'Quick Links'),
  quickLinks: [
    { name: say('footer.nav_about', 'Us'), href: page('/about') },
    { name: say('footer.nav_workshops', 'Masterclass'), href: page('/workshops') },
    { name: say('footer.nav_partnership', 'Partnership'), href: page('/partnership') },
    { name: say('footer.nav_clients', 'Patron'), href: page('/clients') },
    { name: say('footer.nav_team', 'Team'), href: page('/team') },
    { name: 'Blog', href: '' }, // the blog's own home page, in the reader's language
    { name: say('footer.nav_testimonials', 'Acknowledgements'), href: page('/testimonials') },
  ],
  servicesTitle: say('footer.services_title', 'Services'),
  services: ['On-Camera Grooming', 'Continuity Styling', 'Executive Styling', 'Event & Live Coverage Support', 'Emergency Response'],
  contactTitle: say('footer.contact_title', 'Contact'),
  phone: live.contact.phone,
  email: live.contact.email,
  place: live.contact.place,
  industries: ["Men's Grooming", 'Gents Salon', "Men's Salon", 'Barber Shop', 'Dubai Salons', 'Dubai Barbers', 'Grooming In Dubai'],
  rights: 'New Look 1973 Gents Salon LLC. All rights reserved.',
  small: [
    { name: 'Partnership', href: page('/partnership') },
    { name: 'Privacy Policy', href: page('/privacy-policy') },
    { name: 'Terms & Conditions', href: page('/terms-and-conditions') },
    { name: 'Contact', href: page('/contact') },
  ],
};
