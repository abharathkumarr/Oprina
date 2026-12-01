import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { CheckCircle } from 'lucide-react';
import UnauthenticatedNavbar from '../components/UnauthenticatedNavbar';
import MinimalFooter from '../components/MinimalFooter';
import Button from '../components/Button';
import { useAuth } from '../context/AuthContext';
import '../styles/AuthPages.css';


export default ThankYou;
