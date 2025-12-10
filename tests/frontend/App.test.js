import React from 'react';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from 'react-query';
import App from '../App';

// Mock the AuthContext
jest.mock('../contexts/AuthContext', () => ({
  AuthProvider: ({ children }) => children,
  useAuth: () => ({
    isAuthenticated: false,
    isLoading: false,
    user: null
  })
}));

// Mock API calls
jest.mock('../services/api', () => ({
  authAPI: {
    login: jest.fn(),
    register: jest.fn(),
    getProfile: jest.fn()
  },
  scansAPI: {
    getScans: jest.fn(),
    getScan: jest.fn(),
    createScan: jest.fn(),
    getScanVulnerabilities: jest.fn(),
    stopScan: jest.fn(),
    downloadReport: jest.fn()
  }
}));

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: false
    }
  }
});

const renderWithProviders = (component) => {
  return render(
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        {component}
      </BrowserRouter>
    </QueryClientProvider>
  );
};

describe('App Component', () => {
  test('renders without crashing', () => {
    renderWithProviders(<App />);
    expect(document.body).toBeInTheDocument();
  });

  test('renders login page by default when not authenticated', () => {
    renderWithProviders(<App />);
    expect(screen.getByText(/Sign in to VulnScanner/i)).toBeInTheDocument();
  });

  test('navigates to register page when clicking register link', () => {
    renderWithProviders(<App />);
    const registerLink = screen.getByText(/Sign up/i);
    expect(registerLink.closest('a')).toHaveAttribute('href', '/register');
  });
});

describe('Navbar Component', () => {
  test('shows login/register buttons when not authenticated', () => {
    renderWithProviders(<App />);
    expect(screen.getByText('Login')).toBeInTheDocument();
    expect(screen.getByText('Register')).toBeInTheDocument();
  });
});

describe('Login Component', () => {
  test('renders login form', () => {
    renderWithProviders(<App />);
    expect(screen.getByLabelText(/email address/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
    expect(screen.getByText(/Sign in/i)).toBeInTheDocument();
  });
});