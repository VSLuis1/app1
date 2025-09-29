import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Image } from 'react-native';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';

export default function WelcomeScreen() {
  const router = useRouter();

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      
      {/* Hero Section */}
      <View style={styles.hero}>
        <View style={styles.logoContainer}>
          <View style={styles.logo}>
            <Text style={styles.logoText}>+</Text>
          </View>
          <Text style={styles.appName}>MedLink</Text>
        </View>
        <Text style={styles.tagline}>Your Medical Companion</Text>
        <Text style={styles.subtitle}>Connect • Care • Cure</Text>
      </View>

      {/* Role Selection */}
      <View style={styles.roleSection}>
        <Text style={styles.sectionTitle}>Choose Your Role</Text>
        
        <TouchableOpacity 
          style={[styles.roleCard, styles.userCard]}
          onPress={() => router.push('/auth/user-login')}
          activeOpacity={0.8}
        >
          <View style={styles.roleIcon}>
            <Text style={styles.roleEmoji}>👤</Text>
          </View>
          <View style={styles.roleInfo}>
            <Text style={styles.roleTitle}>Patient</Text>
            <Text style={styles.roleDesc}>Find medicines & health services</Text>
          </View>
        </TouchableOpacity>

        <TouchableOpacity 
          style={[styles.roleCard, styles.hospitalCard]}
          onPress={() => router.push('/auth/hospital-login')}
          activeOpacity={0.8}
        >
          <View style={styles.roleIcon}>
            <Text style={styles.roleEmoji}>🏥</Text>
          </View>
          <View style={styles.roleInfo}>
            <Text style={styles.roleTitle}>Hospital</Text>
            <Text style={styles.roleDesc}>Manage organ availability</Text>
          </View>
        </TouchableOpacity>

        <TouchableOpacity 
          style={[styles.roleCard, styles.shopCard]}
          onPress={() => router.push('/auth/shop-login')}
          activeOpacity={0.8}
        >
          <View style={styles.roleIcon}>
            <Text style={styles.roleEmoji}>💊</Text>
          </View>
          <View style={styles.roleInfo}>
            <Text style={styles.roleTitle}>Medical Shop</Text>
            <Text style={styles.roleDesc}>Manage medicine inventory</Text>
          </View>
        </TouchableOpacity>
      </View>

      {/* Footer */}
      <View style={styles.footer}>
        <Text style={styles.footerText}>Connecting Healthcare Ecosystem</Text>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0a0e1a',
  },
  hero: {
    alignItems: 'center',
    paddingVertical: 60,
    paddingHorizontal: 20,
  },
  logoContainer: {
    alignItems: 'center',
    marginBottom: 20,
  },
  logo: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: '#4c9eff',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 16,
    shadowColor: '#4c9eff',
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.3,
    shadowRadius: 16,
    elevation: 8,
  },
  logoText: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  appName: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#ffffff',
    letterSpacing: 1,
  },
  tagline: {
    fontSize: 18,
    color: '#8892b0',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#64748b',
    fontStyle: 'italic',
  },
  roleSection: {
    flex: 1,
    paddingHorizontal: 20,
  },
  sectionTitle: {
    fontSize: 24,
    fontWeight: '600',
    color: '#ffffff',
    marginBottom: 24,
    textAlign: 'center',
  },
  roleCard: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 20,
    marginBottom: 16,
    borderRadius: 16,
    borderWidth: 1,
    minHeight: 80,
  },
  userCard: {
    backgroundColor: 'rgba(76, 158, 255, 0.1)',
    borderColor: 'rgba(76, 158, 255, 0.3)',
  },
  hospitalCard: {
    backgroundColor: 'rgba(34, 197, 94, 0.1)',
    borderColor: 'rgba(34, 197, 94, 0.3)',
  },
  shopCard: {
    backgroundColor: 'rgba(168, 85, 247, 0.1)',
    borderColor: 'rgba(168, 85, 247, 0.3)',
  },
  roleIcon: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: 'rgba(255, 255, 255, 0.1)',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 16,
  },
  roleEmoji: {
    fontSize: 24,
  },
  roleInfo: {
    flex: 1,
  },
  roleTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#ffffff',
    marginBottom: 4,
  },
  roleDesc: {
    fontSize: 14,
    color: '#8892b0',
    lineHeight: 20,
  },
  footer: {
    padding: 20,
    alignItems: 'center',
  },
  footerText: {
    fontSize: 14,
    color: '#64748b',
    textAlign: 'center',
  },
});
