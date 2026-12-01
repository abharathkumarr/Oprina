import React from 'react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { render, screen } from '@testing-library/react';
import { vi, describe, it, expect } from 'vitest';

let authState = { user: null as unknown, loading: false };

vi.mock('../context/AuthContext', () => ({
  useAuth: () => authState,
}));

import ProtectedRoute from '../components/ProtectedRoute';

describe('ProtectedRoute', () => {
  it('shows loading while authentication initializes', () => {
    authState = { user: null, loading: true };
    render(<ProtectedRoute><div>private</div></ProtectedRoute>, { wrapper: MemoryRouter });
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });

  it('redirects unauthenticated users to login', () => {
    authState = { user: null, loading: false };
    render(
      <MemoryRouter initialEntries={['/dashboard']}>
        <Routes>
          <Route path="/dashboard" element={<ProtectedRoute><div>private</div></ProtectedRoute>} />
          <Route path="/login" element={<div>login page</div>} />
        </Routes>
      </MemoryRouter>,
    );
    expect(screen.getByText('login page')).toBeInTheDocument();
  });

  it('renders private children for authenticated users', () => {
    authState = { user: { id: 'user-1' }, loading: false };
    render(
      <MemoryRouter>
        <ProtectedRoute><div>private content</div></ProtectedRoute>
      </MemoryRouter>,
    );
    expect(screen.getByText('private content')).toBeInTheDocument();
  });
});
