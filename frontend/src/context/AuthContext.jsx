import React, { createContext, useContext, useState } from 'react';
import { apiFetch, clearSession, getStoredUser, getTokens, setSession } from '../lib/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => (getTokens().access ? getStoredUser() : null));

  const login = async (email, password) => {
    const data = await apiFetch('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    setSession(data.access_token, data.refresh_token, data.user);
    setUser(data.user);
    return data.user;
  };

  const register = async (payload) => {
    const data = await apiFetch('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
    setSession(data.access_token, data.refresh_token, data.user);
    setUser(data.user);
    return data.user;
  };

  const refreshProfile = async () => {
    const profile = await apiFetch('/api/auth/me');
    setSession(null, null, profile);
    setUser(profile);
    return profile;
  };

  const logout = () => {
    clearSession();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, setUser, login, register, refreshProfile, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
