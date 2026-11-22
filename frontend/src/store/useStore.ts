import { useState, useEffect } from 'react';
import { User, OverviewAnalytics } from '../types';
import { api } from '../services/api';

export function useAppStore() {
  const [user, setUser] = useState<User | null>({
    id: 'usr-admin-demo',
    email: 'admin@flowpilot.ai',
    full_name: 'Alex Rivera (Admin)',
    is_active: true,
    is_staff: true,
    organizations: [{
      organization_id: 'org-demo',
      organization_name: 'Acme Global Operations',
      organization_slug: 'acme-global',
      role: 'ADMIN'
    }]
  });

  const [activeOrg, setActiveOrg] = useState<string>('Acme Global Operations');
  const [notificationCount, setNotificationCount] = useState<number>(2);

  return {
    user,
    setUser,
    activeOrg,
    setActiveOrg,
    notificationCount,
    setNotificationCount,
  };
}
