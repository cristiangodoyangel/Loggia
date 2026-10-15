export interface NavItem {
  label: string;
  href: string;
}

export interface HourRange {
  days: string;
  time: string;
}

export interface OpeningHoursSpecification {
  dayOfWeek: string[];
  opens: string;
  closes: string;
}

export interface SocialLink {
  name: string;
  href: string;
}

export interface SiteConfig {
  name: string;
  legalName: string;
  tagline: string;
  description: string;
  url: string;
  logo: string;
  favicon: string;
  ogImage: string;
  contact: {
    phone: { display: string; href: string };
    whatsapp: { display: string; href: string };
    email: { display: string; href: string };
  };
  address: {
    street: string;
    city: string;
    region: string;
    country: string;
    postalCode: string;
    latitude: number;
    longitude: number;
  };
  hours: HourRange[];
  openingHoursSpecification: OpeningHoursSpecification[];
  social: SocialLink[];
  seo: {
    title: string;
    description: string;
    keywords: string[];
    locale: string;
    ogType: string;
    twitterCard: string;
  };
  navigation: NavItem[];
  footerLinks: NavItem[];
  forms: {
    endpoint: string;
  };
}

const phoneRaw = '+5699999999';
const whatsappRaw = '+5699999999';
const emailRaw = 'correo@correo.cl';

const toTelHref = (p: string): string => `tel:${p.replace(/[^\d+]/g, '')}`;
const toWhatsAppHref = (p: string): string =>
  `https://wa.me/${p.replace(/\D/g, '')}`;
const toMailtoHref = (e: string): string => `mailto:${e}`;

const latitude = -29.9028;
const longitude = -71.252;

export const siteConfig: SiteConfig = {
  name: 'Bar Loggia',
  legalName: 'Bar Loggia SpA',
  tagline: 'Cerveza artesanal y pizza al horno',
  description:
    'Bar Loggia es un bar de cerveza artesanal y pizza al horno en La Serena. Reserva tu mesa, disfruta de coctelería de autor, tablas para compartir y un ambiente cálido en el centro de la ciudad.',
  url: 'https://barloggia.cl',
  logo: '/logo.png',
  favicon: '/favicon.svg',
  ogImage: '/logo.png',

  contact: {
    phone: { display: phoneRaw, href: toTelHref(phoneRaw) },
    whatsapp: { display: whatsappRaw, href: toWhatsAppHref(whatsappRaw) },
    email: { display: emailRaw, href: toMailtoHref(emailRaw) },
  },

  address: {
    street: 'Avda Argentina 3256',
    city: 'La Serena',
    region: 'Coquimbo',
    country: 'Chile',
    postalCode: '1700000',
    latitude,
    longitude,
  },

  hours: [
    { days: 'Lunes a Jueves', time: '18:00 – 00:00' },
    { days: 'Viernes y Sábado', time: '18:00 – 02:30' },
    { days: 'Domingo', time: '18:00 – 00:00' },
  ],

  openingHoursSpecification: [
    {
      dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
      opens: '18:00',
      closes: '00:00',
    },
    {
      dayOfWeek: ['Friday', 'Saturday'],
      opens: '18:00',
      closes: '02:30',
    },
    {
      dayOfWeek: ['Sunday'],
      opens: '18:00',
      closes: '00:00',
    },
  ],

  social: [
    { name: 'Instagram', href: 'https://www.instagram.com/barloggia' },
    { name: 'Facebook', href: 'https://www.facebook.com/barloggia' },
    { name: 'TikTok', href: 'https://www.tiktok.com/@barloggia' },
  ],

  seo: {
    title: 'Bar Loggia | Bar de Cerveza Artesanal y Pizza en La Serena, Chile',
    description:
      'Bar Loggia, bar de cerveza artesanal y pizza al horno en La Serena, Chile. Reserva tu mesa, coctelería de autor y tablas para compartir. Avda Argentina 3256.',
    keywords: [
      'bar la serena',
      'cerveza artesanal la serena',
      'pizza la serena',
      'bar cerveza pizza',
      'reservas bar la serena',
      'coctelería la serena',
      'bar loggia',
    ],
    locale: 'es_CL',
    ogType: 'website',
    twitterCard: 'summary_large_image',
  },

  navigation: [
    { label: 'Bar', href: '#bar' },
    { label: 'Galería', href: '#galeria' },
    { label: 'Ubicación', href: '#ubicacion' },
    { label: 'Contacto', href: '#contacto' },
  ],

  footerLinks: [
    { label: 'Inicio', href: '#inicio' },
    { label: 'Bar', href: '#bar' },
    { label: 'Galería', href: '#galeria' },
    { label: 'Ubicación', href: '#ubicacion' },
    { label: 'Contacto', href: '#contacto' },
  ],

  forms: {
    endpoint: '',
  },
};

export const mapsEmbedUrl = `https://www.google.com/maps?q=${latitude},${longitude}&z=16&output=embed`;
export const mapsDirectionsUrl = `https://www.google.com/maps/dir/?api=1&destination=${latitude},${longitude}`;
export const wazeDirectionsUrl = `https://waze.com/ul?ll=${latitude},${longitude}&navigate=yes`;

export const whatsAppMessageUrl = (message: string): string =>
  `${siteConfig.contact.whatsapp.href}?text=${encodeURIComponent(message)}`;
