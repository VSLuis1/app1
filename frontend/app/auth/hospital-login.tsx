import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, Alert, KeyboardAvoidingView, Platform, Keyboard } from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function HospitalLoginScreen() {
  const router = useRouter();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [hospitalId, setHospitalId] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [address, setAddress] = useState('');
  const [phone, setPhone] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    if (!hospitalId.trim() || !password.trim()) {
      Alert.alert('Missing Info', 'Please enter Hospital ID and password');
      return;
    }

    setLoading(true);
    Keyboard.dismiss();

    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/auth/hospital/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          hospital_id: hospitalId.trim(),
          password: password
        })
      });

      if (response.ok) {
        const data = await response.json();
        Alert.alert('Login Successful', 'Welcome to MedLink Hospital Portal!', [
          { text: 'OK', onPress: () => router.replace('/hospital/dashboard') }
        ]);
      } else {
        const error = await response.json();
        Alert.alert('Login Failed', error.detail || 'Invalid credentials');
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to login. Please try again.');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async () => {
    if (!hospitalId.trim() || !password.trim() || !name.trim() || !address.trim() || !phone.trim()) {
      Alert.alert('Missing Info', 'Please fill all required fields');
      return;
    }

    if (phone.length < 10) {
      Alert.alert('Invalid Phone', 'Please enter a valid phone number');
      return;
    }

    setLoading(true);
    Keyboard.dismiss();

    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/auth/hospital/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          hospital_id: hospitalId.trim(),
          name: name.trim(),
          address: address.trim(),
          phone: phone.trim(),
          password: password
        })
      });

      if (response.ok) {
        Alert.alert(
          'Registration Successful', 
          'Your hospital has been registered. Please wait for admin approval to start using the system.',
          [{ text: 'OK', onPress: () => setMode('login') }]
        );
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

  const renderLoginForm = () => (
    <>
      <Text style={styles.title}>Hospital Login</Text>
      <Text style={styles.subtitle}>Access your hospital management portal</Text>
      
      <TextInput
        style={styles.input}
        placeholder="Hospital ID"
        placeholderTextColor="#64748b"
        value={hospitalId}
        onChangeText={setHospitalId}
        autoCapitalize="none"
        autoFocus
      />

      <TextInput
        style={styles.input}
        placeholder="Password"
        placeholderTextColor="#64748b"
        value={password}
        onChangeText={setPassword}
        secureTextEntry
      />

      <TouchableOpacity 
        style={[styles.primaryButton, loading && styles.disabledButton]} 
        onPress={handleLogin}
        disabled={loading || !hospitalId.trim() || !password.trim()}
      >
        <Text style={styles.buttonText}>
          {loading ? 'Logging in...' : 'Login'}
        </Text>
      </TouchableOpacity>

      <TouchableOpacity 
        style={styles.secondaryButton}
        onPress={() => setMode('register')}
      >
        <Text style={styles.secondaryButtonText}>New Hospital? Register Here</Text>
      </TouchableOpacity>
    </>
  );

  const renderRegisterForm = () => (
    <>
      <Text style={styles.title}>Hospital Registration</Text>
      <Text style={styles.subtitle}>Register your hospital with MedLink</Text>
      
      <TextInput
        style={styles.input}
        placeholder="Hospital ID (e.g., HOSP001)"
        placeholderTextColor="#64748b"
        value={hospitalId}
        onChangeText={setHospitalId}
        autoCapitalize="characters"
        autoFocus
      />

      <TextInput
        style={styles.input}
        placeholder="Hospital Name"
        placeholderTextColor="#64748b"
        value={name}
        onChangeText={setName}
      />

      <TextInput
        style={[styles.input, styles.multilineInput]}
        placeholder="Complete Address"
        placeholderTextColor="#64748b"
        value={address}
        onChangeText={setAddress}
        multiline
        numberOfLines={3}
      />

      <TextInput
        style={styles.input}
        placeholder="Contact Phone"
        placeholderTextColor="#64748b"
        value={phone}
        onChangeText={setPhone}
        keyboardType="phone-pad"
      />

      <TextInput
        style={styles.input}
        placeholder="Create Password"
        placeholderTextColor="#64748b"
        value={password}
        onChangeText={setPassword}
        secureTextEntry
      />

      <TouchableOpacity 
        style={[styles.primaryButton, loading && styles.disabledButton]} 
        onPress={handleRegister}
        disabled={loading}
      >
        <Text style={styles.buttonText}>
          {loading ? 'Registering...' : 'Register Hospital'}
        </Text>
      </TouchableOpacity>

      <TouchableOpacity 
        style={styles.secondaryButton}
        onPress={() => setMode('login')}
      >
        <Text style={styles.secondaryButtonText}>Already Registered? Login</Text>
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
          {mode === 'login' ? renderLoginForm() : renderRegisterForm()}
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
    color: '#22c55e',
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
  input: {
    height: 56,
    borderWidth: 1,
    borderColor: '#374151',
    borderRadius: 12,
    paddingHorizontal: 16,
    fontSize: 16,
    color: '#ffffff',
    backgroundColor: '#1f2937',
    marginBottom: 16,
  },
  multilineInput: {
    height: 80,
    textAlignVertical: 'top',
    paddingTop: 16,
  },
  primaryButton: {
    backgroundColor: '#22c55e',
    height: 56,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 16,
    marginTop: 8,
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
    color: '#22c55e',
    fontWeight: '500',
  },
});
