export interface NavItem {
  label: string;
  href: string;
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
    adminCampaigns: string;
    adminFlyer: string;
  };
}

export interface RewardCycle {
  cycle: number;
  prize: string;
  icon: string;
  description: string;
}

export interface SiteConfig {
  name: string;
  tagline: string;
  description: string;
  webUrl: string;
  api: ApiConfig;
  rewards: {
    maxPoints: number;
    totalCycles: number;
    cycles: RewardCycle[];
    prize: string;
    cycleLabel: string;
  };
  storage: {
    accessToken: string;
    refreshToken: string;
    isStaff: string;
    user: string;
  };
  navigation: NavItem[];
  texts: {
    auth: {
      loginTitle: string;
      registerTitle: string;
      emailLabel: string;
      passwordLabel: string;
      confirmPasswordLabel: string;
      fullNameLabel: string;
      phoneLabel: string;
      birthDateLabel: string;
      consentLabel: string;
      marketingConsentLabel: string;
      loginButton: string;
      registerButton: string;
      switchToRegister: string;
      switchToLogin: string;
      genericError: string;
    };
    dashboard: {
      title: string;
      subtitle: string;
      pointsLabel: string;
      claimButton: string;
      claimSuccess: string;
      claimError: string;
      unlockedTitle: string;
      unlockedDescription: string;
      logout: string;
    };
    admin: {
      title: string;
      subtitle: string;
      searchPlaceholder: string;
      filterAll: string;
      filterUnlocked: string;
      filterVisitedToday: string;
      colClient: string;
      colPhone: string;
      colVisits: string;
      colProgress: string;
      colStatus: string;
      colActions: string;
      claimButton: string;
      claimed: string;
      unlockedBadge: string;
      visitedTodayBadge: string;
      empty: string;
      unauthorized: string;
      error: string;
      loading: string;
      loginTitle: string;
      loginSubtitle: string;
      notAdmin: string;
      invalidCredentials: string;
      prev: string;
      next: string;
      logout: string;
    };
  };
}

const API_BASE_URL = import.meta.env.PUBLIC_API_URL ?? 'http://localhost:8000/api';
const WEB_URL = import.meta.env.PUBLIC_WEB_URL ?? 'https://loggia.cl';

export const siteConfig: SiteConfig = {
  name: 'Club Loggia',
  tagline: 'Programa de fidelidad',
  description:
    'Suma una visita cada día que nos acompañes y desbloquea una cerveza de regalo al completar tu vaso.',
  webUrl: WEB_URL,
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
      adminCampaigns: `${API_BASE_URL}/admin/campaigns/`,
      adminFlyer: `${API_BASE_URL}/admin/flyer/`,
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
    { label: 'Inicio', href: '/' },
    { label: 'Mi progreso', href: '/dashboard' },
    { label: 'Menú QR', href: '/menu' },
  ],
  texts: {
    auth: {
      loginTitle: 'Inicia sesión',
      registerTitle: 'Crea tu cuenta',
      emailLabel: 'Email',
      passwordLabel: 'Contraseña',
      confirmPasswordLabel: 'Confirmar contraseña',
      fullNameLabel: 'Nombre completo',
      phoneLabel: 'Teléfono',
      birthDateLabel: 'Fecha de nacimiento',
      consentLabel:
        'Acepto el tratamiento de mis datos personales según la política de privacidad.',
      marketingConsentLabel:
        'Quiero recibir ofertas, descuentos de cumpleaños y promociones por correo.',
      loginButton: 'Entrar',
      registerButton: 'Registrarme',
      switchToRegister: '¿No tienes cuenta? Regístrate',
      switchToLogin: '¿Ya tienes cuenta? Inicia sesión',
      genericError: 'Algo salió mal. Inténtalo de nuevo.',
    },
    dashboard: {
      title: 'Mi progreso',
      subtitle: 'Reclama tu visita de hoy y llena el vaso para ganar.',
      pointsLabel: 'visitas',
      claimButton: 'Reclamar visita',
      claimSuccess: '¡Visita registrada!',
      claimError: 'Ya reclamaste tu visita de hoy.',
      unlockedTitle: '¡Premio desbloqueado!',
      unlockedDescription: 'Mostra esta pantalla en la barra para canjear tu premio.',
      logout: 'Cerrar sesión',
    },
    admin: {
      title: 'Panel de administración',
      subtitle: 'Gestiona a los clientes y registra sus visitas.',
      searchPlaceholder: 'Buscar por nombre, email o teléfono…',
      filterAll: 'Todos',
      filterUnlocked: 'Premio desbloqueado',
      filterVisitedToday: 'Visitó hoy',
      colClient: 'Cliente',
      colPhone: 'Teléfono',
      colVisits: 'Visitas',
      colProgress: 'Progreso',
      colStatus: 'Estado',
      colActions: 'Acciones',
      claimButton: 'Registrar visita',
      claimed: 'Visita registrada',
      unlockedBadge: 'Premio desbloqueado',
      visitedTodayBadge: 'Visitó hoy',
      empty: 'No hay clientes que coincidan.',
      unauthorized: 'Acceso restringido: solo administradores.',
      error: 'No se pudieron cargar los clientes.',
      loading: 'Cargando clientes…',
      loginTitle: 'Acceso de administrador',
      loginSubtitle: 'Ingresa con tu cuenta de administrador para gestionar el club.',
      notAdmin: 'Tu cuenta no tiene permisos de administrador.',
      invalidCredentials: 'Credenciales inválidas. Inténtalo de nuevo.',
      prev: 'Anterior',
      next: 'Siguiente',
      logout: 'Cerrar sesión',
    },
  },
};
