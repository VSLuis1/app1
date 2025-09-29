import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, Alert, KeyboardAvoidingView, Platform, Keyboard } from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function UserLoginScreen() {
  const router = useRouter();
  const [step, setStep] = useState<'phone' | 'register' | 'otp'>('phone');
  const [phoneNumber, setPhoneNumber] = useState('');
  const [name, setName] = useState('');
  const [otp, setOtp] = useState('');
  const [loading, setLoading] = useState(false);

  const validatePhone = (phone: string) => {
    return phone.length >= 10 && /^[0-9]+$/.test(phone);
  };

  const handlePhoneSubmit = async () => {
    if (!validatePhone(phoneNumber)) {
      Alert.alert('Invalid Phone', 'Please enter a valid 10-digit phone number');
      return;
    }

    setLoading(true);
    Keyboard.dismiss();

    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/auth/request-otp`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ phone_number: phoneNumber })
      });

      if (response.status === 404) {
        // User not found, go to registration
        setStep('register');
      } else if (response.ok) {
        // User exists, go to OTP verification
        const data = await response.json();
        Alert.alert('OTP Sent', `Your OTP is: ${data.otp}`);
        setStep('otp');
      } else {
        throw new Error('Failed to process request');
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to process your request. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async () => {
    if (!name.trim()) {
      Alert.alert('Missing Info', 'Please enter your name');
      return;
    }

    setLoading(true);
    Keyboard.dismiss();

    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          phone_number: phoneNumber,
          name: name.trim(),
          role: 'user'
        })
      });

      if (response.ok) {
        const data = await response.json();
        Alert.alert('Registration Successful', `Your OTP is: ${data.otp}`);
        setStep('otp');
      } else {
        const error = await response.json();
        Alert.alert('Registration Failed', error.detail || 'Please try again');
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to register. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleOTPVerify = async () => {
    if (otp.length !== 6) {
      Alert.alert('Invalid OTP', 'Please enter the 6-digit OTP');
      return;
    }

    setLoading(true);
    Keyboard.dismiss();

    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/auth/verify-otp`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          phone_number: phoneNumber,
          otp_code: otp
        })
      });

      if (response.ok) {
        const data = await response.json();
        // Store token and user data (implement AsyncStorage later)
        Alert.alert('Login Successful', 'Welcome to MedLink!', [
          { text: 'OK', onPress: () => router.replace('/user/dashboard') }
        ]);
      } else {
        const error = await response.json();
        Alert.alert('Verification Failed', error.detail || 'Invalid OTP');
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to verify OTP. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const renderPhoneStep = () => (
    <>
      <Text style={styles.title}>Enter Phone Number</Text>
      <Text style={styles.subtitle}>We'll send you an OTP to verify your number</Text>
      
      <View style={styles.inputContainer}>
        <Text style={styles.countryCode}>+91</Text>
        <TextInput
          style={styles.phoneInput}
          placeholder="Enter phone number"
          placeholderTextColor="#64748b"
          value={phoneNumber}
          onChangeText={setPhoneNumber}
          keyboardType="numeric"
          maxLength={10}
          autoFocus
        />
      </View>

      <TouchableOpacity 
        style={[styles.primaryButton, loading && styles.disabledButton]} 
        onPress={handlePhoneSubmit}
        disabled={loading || !validatePhone(phoneNumber)}
      >
        <Text style={styles.buttonText}>
          {loading ? 'Processing...' : 'Continue'}
        </Text>
      </TouchableOpacity>
    </>
  );

  const renderRegisterStep = () => (
    <>
      <Text style={styles.title}>Create Account</Text>
      <Text style={styles.subtitle}>Please enter your name to complete registration</Text>
      
      <TextInput
        style={styles.input}
        placeholder="Enter your full name"
        placeholderTextColor="#64748b"
        value={name}
        onChangeText={setName}
        autoFocus
      />

      <TouchableOpacity 
        style={[styles.primaryButton, loading && styles.disabledButton]} 
        onPress={handleRegister}
        disabled={loading || !name.trim()}
      >
        <Text style={styles.buttonText}>
          {loading ? 'Creating Account...' : 'Register & Send OTP'}
        </Text>
      </TouchableOpacity>

      <TouchableOpacity 
        style={styles.secondaryButton}
        onPress={() => setStep('phone')}
      >
        <Text style={styles.secondaryButtonText}>Back</Text>
      </TouchableOpacity>
    </>
  );

  const renderOTPStep = () => (
    <>
      <Text style={styles.title}>Verify OTP</Text>
      <Text style={styles.subtitle}>
        Enter the 6-digit code sent to +91 {phoneNumber}
      </Text>
      
      <TextInput
        style={[styles.input, styles.otpInput]}
        placeholder="Enter 6-digit OTP"
        placeholderTextColor="#64748b"
        value={otp}
        onChangeText={setOtp}
        keyboardType="numeric"
        maxLength={6}
        autoFocus
        textAlign="center"
      />

      <TouchableOpacity 
        style={[styles.primaryButton, loading && styles.disabledButton]} 
        onPress={handleOTPVerify}
        disabled={loading || otp.length !== 6}
      >
        <Text style={styles.buttonText}>
          {loading ? 'Verifying...' : 'Verify & Login'}
        </Text>
      </TouchableOpacity>

      <TouchableOpacity 
        style={styles.secondaryButton}
        onPress={() => setStep('phone')}
      >
        <Text style={styles.secondaryButtonText}>Change Number</Text>
      </TouchableOpacity>
    </>
  );

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      <KeyboardAvoidingView 
        style={styles.content} 
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      >
        <View style={styles.header}>
          <TouchableOpacity onPress={() => router.back()}>
            <Text style={styles.backButton}>← Back</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.formContainer}>
          {step === 'phone' && renderPhoneStep()}
          {step === 'register' && renderRegisterStep()}
          {step === 'otp' && renderOTPStep()}
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0e1a',
  },
  content: {
    flex: 1,
  },
  header: {
    paddingHorizontal: 20,
    paddingTop: 10,
  },
  backButton: {
    fontSize: 16,
    color: '#4c9eff',
    fontWeight: '500',
  },
  formContainer: {
    flex: 1,
    paddingHorizontal: 20,
    paddingTop: 40,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#ffffff',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#8892b0',
    marginBottom: 32,
    lineHeight: 22,
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 24,
    borderWidth: 1,
    borderColor: '#374151',
    borderRadius: 12,
    backgroundColor: '#1f2937',
  },
  countryCode: {
    paddingLeft: 16,
    paddingRight: 8,
    fontSize: 16,
    color: '#ffffff',
    fontWeight: '500',
  },
  phoneInput: {
    flex: 1,
    height: 56,
    fontSize: 16,
    color: '#ffffff',
    paddingRight: 16,
  },
  input: {
    height: 56,
    borderWidth: 1,
    borderColor: '#374151',
    borderRadius: 12,
    paddingHorizontal: 16,
    fontSize: 16,
    color: '#ffffff',
    backgroundColor: '#1f2937',
    marginBottom: 24,
  },
  otpInput: {
    fontSize: 24,
    fontWeight: 'bold',
    letterSpacing: 8,
  },
  primaryButton: {
    backgroundColor: '#4c9eff',
    height: 56,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 16,
  },
  disabledButton: {
    backgroundColor: '#374151',
  },
  buttonText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#ffffff',
  },
  secondaryButton: {
    height: 48,
    alignItems: 'center',
    justifyContent: 'center',
  },
  secondaryButtonText: {
    fontSize: 16,
    color: '#4c9eff',
    fontWeight: '500',
  },
});
