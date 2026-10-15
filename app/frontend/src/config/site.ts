export interface NavItem {
  label: string;
  href: string;
}

export interface ApiConfig {
  baseUrl: string;
  endpoints: {
    register: string;
    login: string;
    status: string;
    claim: string;
  };
}

export interface SiteConfig {
  name: string;
  tagline: string;
  description: string;
  api: ApiConfig;
  rewards: {
    maxPoints: number;
    prize: string;
    cycleLabel: string;
  };
  storage: {
    accessToken: string;
    refreshToken: string;
  };
  navigation: NavItem[];
  texts: {
    auth: {
      loginTitle: string;
      registerTitle: string;
      emailLabel: string;
      passwordLabel: string;
      firstNameLabel: string;
      phoneLabel: string;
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
  };
}

const API_BASE_URL = import.meta.env.PUBLIC_API_URL ?? 'http://localhost:8000/api';

export const siteConfig: SiteConfig = {
  name: 'Loggia',
  tagline: 'Programa de fidelidad',
  description:
    'Suma una visita cada día que nos acompañes y desbloquea una cerveza de regalo al completar tu vaso.',
  api: {
    baseUrl: API_BASE_URL,
    endpoints: {
      register: `${API_BASE_URL}/auth/register/`,
      login: `${API_BASE_URL}/auth/login/`,
      status: `${API_BASE_URL}/rewards/status/`,
      claim: `${API_BASE_URL}/rewards/claim/`,
    },
  },
  rewards: {
    maxPoints: 5,
    prize: 'Cerveza de regalo',
    cycleLabel: 'visitas',
  },
  storage: {
    accessToken: 'loggia_access',
    refreshToken: 'loggia_refresh',
  },
  navigation: [
    { label: 'Inicio', href: '/' },
    { label: 'Mi progreso', href: '/dashboard' },
  ],
  texts: {
    auth: {
      loginTitle: 'Inicia sesión',
      registerTitle: 'Crea tu cuenta',
      emailLabel: 'Email',
      passwordLabel: 'Contraseña',
      firstNameLabel: 'Nombre',
      phoneLabel: 'Teléfono',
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
  },
};
