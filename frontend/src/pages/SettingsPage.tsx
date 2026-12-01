import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Mail, Calendar, HardDrive, User, Lock, LogOut, Trash2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import Button from '../components/Button';
import MinimalFooter from '../components/MinimalFooter';
import '../styles/SettingsPage.css';

type TabType = 'profile' | 'connected-apps' | 'account';


export default SettingsPage;
