import React, { createContext, useContext, useState, ReactNode, useEffect } from 'react';
import { api } from '../lib/api';

export interface Provider {
  id: string;
  provider_id?: number;
  userId?: string;
  user_id?: number;
  name: string;
  specialty: string;
  shop_name?: string;
  location?: string;
  type: string;
  image: string;
  available: boolean;
  nextSlot: string;
  rating: number;
  reviews: number;
  bio: string;
  services?: { service_id: number; name: string; price: number }[];
}

export interface Appointment {
  id: string;
  providerId: string;
  providerName: string;
  service: string;
  date: string;
  time: string;
  status: string;
  image: string;
  price?: number;
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  time: string;
  unread: boolean;
}

interface AppContextType {
  providers: Provider[];
  appointments: Appointment[];
  notifications: Notification[];
  user: any;
  login: (userData: any) => void;
  logout: () => void;
  refreshProviders: () => Promise<void>;
  refreshAppointments: () => Promise<void>;
  refreshNotifications: () => Promise<void>;
  addAppointment: (appointmentData: {
    providerId: number | string;
    serviceId: number | string;
    slotId: number | string;
    scheduledAt: string;
  }) => Promise<void>;
  cancelAppointment: (id: string) => Promise<void>;
  rescheduleAppointment: (id: string, scheduledAt: string) => Promise<void>;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export function AppProvider({ children }: { children: ReactNode }) {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  // Restore previous session from localStorage on first load
  const [user, setUser] = useState<any>(() => api.getSession());

  const refreshProviders = async () => {
    try {
      const data = await api.getProviders();
      setProviders(data);
    } catch (e) {
      console.error("Failed to load providers:", e);
    }
  };

  const refreshAppointments = async () => {
    if (!user) return;
    try {
      const data = await api.getAppointments();
      setAppointments(data);
    } catch (e) {
      console.error("Failed to load appointments:", e);
    }
  };

  const refreshNotifications = async () => {
    if (!user) return;
    try {
      const data = await api.getNotifications();
      setNotifications(data);
    } catch (e) {
      console.error("Failed to load notifications:", e);
    }
  };

  useEffect(() => {
    refreshProviders();
    if (user) {
      refreshAppointments();
      refreshNotifications();
    }
  }, [user]);

  const login = (userData: any) => setUser(userData);

  const logout = () => {
    api.logout();
    setUser(null);
    setAppointments([]);
    setNotifications([]);
  };

  const addAppointment = async (appointmentData: {
    providerId: number | string;
    serviceId: number | string;
    slotId: number | string;
    scheduledAt: string;
  }) => {
    await api.createAppointment(appointmentData);
    await refreshAppointments();
    await refreshNotifications();
  };

  const cancelAppointment = async (id: string) => {
    await api.updateAppointmentStatus(id, 'cancelled');
    await refreshAppointments();
    await refreshNotifications();
  };

  const rescheduleAppointment = async (id: string, scheduledAt: string) => {
    await api.rescheduleAppointment(id, scheduledAt);
    await refreshAppointments();
    await refreshNotifications();
  };

  return (
    <AppContext.Provider value={{
      providers,
      appointments,
      notifications,
      user,
      login,
      logout,
      refreshProviders,
      refreshAppointments,
      refreshNotifications,
      addAppointment,
      cancelAppointment,
      rescheduleAppointment,
    }}>
      {children}
    </AppContext.Provider>
  );
}

export function useAppContext() {
  const context = useContext(AppContext);
  if (context === undefined) {
    throw new Error('useAppContext must be used within an AppProvider');
  }
  return context;
}
