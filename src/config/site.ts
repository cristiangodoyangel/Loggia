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

export interface RewardCycle {
  cycle: number;
  prize: string;
  icon: string;
  description: string;
}

export interface ApiConfig {
  baseUrl: string;
  endpoints: {
    register: string;
    login: string;
    refresh: string;
    me: string;
    status: string;
    claim: string;
    adminUsers: string;
    menu: string;
    adminMenuItems: string;
    adminMenuCategories: string;
    reservations: string;
    flyer: string;
  };
}

export interface SiteConfig {
  name: string;
  legalName: string;
  rut: string;
  tagline: string;
  description: string;
  url: string;
  appUrl: string;
  logo: string;
  favicon: string;
  ogImage: string;
  api: ApiConfig;
  rewards: {
    maxPoints: number;
    totalCycles: number;
    prize: string;
    cycleLabel: string;
    cycles: RewardCycle[];
  };
  storage: {
    accessToken: string;
    refreshToken: string;
    isStaff: string;
    user: string;
  };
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

const phoneRaw = '+56 9 3665 0633';
const whatsappRaw = '+56 9 3665 0633';
const emailRaw = 'contacto@loggia.cl';

const toTelHref = (p: string): string => `tel:${p.replace(/[^\d+]/g, '')}`;
const toWhatsAppHref = (p: string): string =>
  `https://wa.me/${p.replace(/\D/g, '')}`;
const toMailtoHref = (e: string): string => `mailto:${e}`;

const latitude = -29.938739;
const longitude = -71.25034;

const API_BASE_URL =
  import.meta.env.PUBLIC_API_URL ?? 'http://localhost:8000/api';

const APP_URL = import.meta.env.PUBLIC_APP_URL ?? 'https://app.loggia.cl';

export const siteConfig: SiteConfig = {
  name: 'Club Loggia',
  legalName: 'Sociedad Cervecera Loggia Ltda.',
  rut: '76.904.388-8',
  tagline: 'Se parte del club 🍻',
  description:
    'Club Loggia es un bar de cerveza artesanal y pizza al horno en La Serena. Reserva tu mesa, disfruta de coctelería de autor, tablas para compartir y un ambiente cálido en Avenida Cuatro Esquinas 1201.',
  url: 'https://loggia.cl',
  appUrl: APP_URL,
  logo: '/logo.png',
  favicon: '/loggia.ico',
  ogImage: '/logo.png',

  contact: {
    phone: { display: phoneRaw, href: toTelHref(phoneRaw) },
    whatsapp: { display: whatsappRaw, href: toWhatsAppHref(whatsappRaw) },
    email: { display: emailRaw, href: toMailtoHref(emailRaw) },
  },

  address: {
    street: 'Avenida Cuatro Esquinas 1201',
    city: 'La Serena',
    region: 'Región de Coquimbo',
    country: 'Chile',
    postalCode: '1700000',
    latitude,
    longitude,
  },

  hours: [
    { days: 'Lunes a Jueves', time: '18:00 – 01:00 hrs' },
    { days: 'Viernes y Sábado', time: '18:00 – 02:00 hrs' },
    { days: 'Domingo', time: 'CERRADO' },
  ],

  openingHoursSpecification: [
    {
      dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
      opens: '18:00',
      closes: '01:00',
    },
    {
      dayOfWeek: ['Friday', 'Saturday'],
      opens: '18:00',
      closes: '02:00',
    },
  ],

  social: [
    { name: 'Instagram', href: 'https://www.instagram.com/club.loggia/' },
    {
      name: 'Facebook',
      href: 'https://www.facebook.com/profile.php?id=61595625590828',
    },
  ],

  seo: {
    title: 'Club Loggia | Bar de Cerveza Artesanal y Pizza en La Serena, Chile',
    description:
      'Club Loggia, bar de cerveza artesanal y pizza al horno en La Serena, Chile. Reserva tu mesa, coctelería de autor y tablas para compartir. Avenida Cuatro Esquinas 1201.',
    keywords: [
      'bar la serena',
      'cerveza artesanal la serena',
      'pizza la serena',
      'bar cerveza pizza',
      'reservas bar la serena',
      'coctelería la serena',
      'club loggia',
      'bar loggia',
    ],
    locale: 'es_CL',
    ogType: 'website',
    twitterCard: 'summary_large_image',
  },

  api: {
    baseUrl: API_BASE_URL,
    endpoints: {
      register: `${API_BASE_URL}/auth/register/`,
      login: `${API_BASE_URL}/auth/login/`,
      refresh: `${API_BASE_URL}/auth/refresh/`,
      me: `${API_BASE_URL}/auth/me/`,
      status: `${API_BASE_URL}/rewards/status/`,
      claim: `${API_BASE_URL}/rewards/claim/`,
      adminUsers: `${API_BASE_URL}/admin/users/`,
      menu: `${API_BASE_URL}/menu/`,
      adminMenuItems: `${API_BASE_URL}/admin/menu/items/`,
      adminMenuCategories: `${API_BASE_URL}/admin/menu/categories/`,
      reservations: `${API_BASE_URL}/reservations/`,
      flyer: `${API_BASE_URL}/flyer/`,
    },
  },

  rewards: {
    maxPoints: 5,
    totalCycles: 5,
    prize: 'Recompensas Loggia',
    cycleLabel: 'visitas',
    cycles: [
      {
        cycle: 1,
        prize: 'Una cerveza',
        icon: '🍺',
        description: '1 schop artesanal de la casa',
      },
      {
        cycle: 2,
        prize: 'Dos cervezas',
        icon: '🍺🍺',
        description: '2 schops artesanales para compartir',
      },
      {
        cycle: 3,
        prize: 'Una tabla',
        icon: '🧀🥩',
        description: 'Tabla de picoteo y fiambres Loggia',
      },
      {
        cycle: 4,
        prize: 'Una pizza familiar',
        icon: '🍕',
        description: 'Pizza familiar artesanal a elección',
      },
      {
        cycle: 5,
        prize: 'Tabla + Cerveza',
        icon: '🧀🥩🍺',
        description: 'Gran tabla de la casa + schops de cortesía',
      },
    ],
  },

  storage: {
    accessToken: 'loggia_access',
    refreshToken: 'loggia_refresh',
    isStaff: 'loggia_is_staff',
    user: 'loggia_user',
  },

  navigation: [
    { label: 'Bar', href: '/#bar' },
    { label: 'Galería', href: '/#galeria' },
    { label: 'Menú QR', href: '/menu' },
    { label: 'Club Recompensas', href: APP_URL },
    { label: 'Ubicación', href: '/#ubicacion' },
    { label: 'Contacto', href: '/#contacto' },
  ],

  footerLinks: [
    { label: 'Inicio', href: '/#inicio' },
    { label: 'Bar', href: '/#bar' },
    { label: 'Galería', href: '/#galeria' },
    { label: 'Club Recompensas', href: APP_URL },
    { label: 'Ubicación', href: '/#ubicacion' },
    { label: 'Contacto', href: '/#contacto' },
  ],

  forms: {
    // Reservas enviadas al backend Django (Opción B) con honeypot anti-bots.
    // El backend además notifica por email/WhatsApp si está habilitado.
    endpoint: `${API_BASE_URL}/reservations/`,
  },
};

const fullAddress = `${siteConfig.address.street}, ${siteConfig.address.city}, ${siteConfig.address.region}, ${siteConfig.address.country}`;

export const mapsEmbedUrl = `https://www.google.com/maps?q=${encodeURIComponent(fullAddress)}&ll=${latitude},${longitude}&z=16&output=embed`;
export const mapsDirectionsUrl = `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(fullAddress)}`;
export const wazeDirectionsUrl = `https://waze.com/ul?ll=${latitude},${longitude}&q=${encodeURIComponent(fullAddress)}&navigate=yes`;

export const whatsAppMessageUrl = (message: string): string =>
  `${siteConfig.contact.whatsapp.href}?text=${encodeURIComponent(message)}`;
