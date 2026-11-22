import React from 'react';
import { Outlet } from 'react-router-dom';
import { Navigation } from '../components/Navigation';
import { Header } from '../components/Header';

export const AppLayout: React.FC = () => {
  return (
    <div className="flex h-screen bg-slate-950 overflow-hidden">
      <Navigation />
      <div className="flex-1 flex flex-col overflow-hidden">
        <Header />
        <main className="flex-1 overflow-y-auto p-6 bg-gradient-to-b from-slate-950 via-slate-900/20 to-slate-950">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
