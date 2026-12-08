import React from 'react';
import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';

import ConversationDisplay from '../components/ConversationDisplay';

describe('ConversationDisplay', () => {
  it('shows no-session state', () => {
    render(<ConversationDisplay messages={[]} activeSessionId={null} />);
    expect(screen.getByText('Start speaking to Oprina')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    render(<ConversationDisplay messages={[]} activeSessionId="session-1" isLoading />);
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });

  it('renders user and assistant messages', () => {
    const messages = [
      { id: '1', sender: 'user' as const, text: 'What is on my calendar?', timestamp: new Date('2026-11-30T12:00:00') },
      { id: '2', sender: 'assistant' as const, text: 'You have no events.', timestamp: new Date('2026-11-30T12:00:01') },
    ];
    render(<ConversationDisplay messages={messages} activeSessionId="session-1" />);
    expect(screen.getByText('What is on my calendar?')).toBeInTheDocument();
    expect(screen.getByText('You have no events.')).toBeInTheDocument();
  });

  it('shows ready state for empty active session', () => {
    render(<ConversationDisplay messages={[]} activeSessionId="session-1" />);
    expect(screen.getByText('Ready to chat!')).toBeInTheDocument();
  });
});
