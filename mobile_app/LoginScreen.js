import React, { useState, useEffect } from 'react';
import {
  View, Text, TextInput, TouchableOpacity,
  StyleSheet, ActivityIndicator, SafeAreaView,
  KeyboardAvoidingView, Platform, Alert,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API = 'http://192.168.31.250:8000/api/v1';

const C = {
  bg: '#07071a', card: '#0d0d28', surface: '#111132',
  violet: '#8b5cf6', vdark: '#7c3aed',
  txt: '#f1f5f9', txt2: '#94a3b8', muted: '#475569',
  border: 'rgba(255,255,255,0.06)', green: '#10b981', red: '#f87171',
};

export default function LoginScreen({ navigation }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [checking, setChecking] = useState(true);
  const [showPass, setShowPass] = useState(false);

  useEffect(() => {
    AsyncStorage.getItem('admin_token').then(token => {
      if (token) navigation.replace('Admin', { token });
      else setChecking(false);
    });
  }, []);

  const handleLogin = async () => {
    if (!username.trim() || !password.trim()) return;
    setLoading(true);
    try {
      const res = await fetch(`${API}/auth/login/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: username.trim(), password }),
      });
      const data = await res.json();
      if (data.token) {
        await AsyncStorage.setItem('admin_token', data.token);
        navigation.replace('Admin', { token: data.token });
      } else {
        Alert.alert('Acesso negado', 'Usuário ou senha incorretos.');
      }
    } catch {
      Alert.alert('Erro de conexão', 'Verifique se o servidor está no ar.');
    }
    setLoading(false);
  };

  if (checking) return (
    <View style={{ flex: 1, backgroundColor: C.bg, alignItems: 'center', justifyContent: 'center' }}>
      <ActivityIndicator size="large" color={C.violet} />
    </View>
  );

  return (
    <SafeAreaView style={s.container}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : 'height'} style={s.inner}>

        {/* Logo */}
        <View style={s.logoWrap}>
          <View style={s.logoIcon}>
            <Text style={s.logoIconTxt}>EC</Text>
          </View>
          <Text style={s.logoText}>Ed<Text style={{ color: C.violet }}>.</Text>Carlos</Text>
          <Text style={s.logoSub}>Acesso ao painel administrativo</Text>
        </View>

        {/* Form */}
        <View style={s.form}>
          <View style={s.fieldWrap}>
            <Text style={s.fieldLabel}>Usuário</Text>
            <TextInput
              style={s.input}
              placeholder="seu usuário"
              placeholderTextColor={C.muted}
              value={username}
              onChangeText={setUsername}
              autoCapitalize="none"
              autoCorrect={false}
              returnKeyType="next"
            />
          </View>

          <View style={s.fieldWrap}>
            <Text style={s.fieldLabel}>Senha</Text>
            <View style={s.passwordWrap}>
              <TextInput
                style={[s.input, { flex: 1, marginBottom: 0 }]}
                placeholder="sua senha"
                placeholderTextColor={C.muted}
                value={password}
                onChangeText={setPassword}
                secureTextEntry={!showPass}
                returnKeyType="done"
                onSubmitEditing={handleLogin}
              />
              <TouchableOpacity style={s.eyeBtn} onPress={() => setShowPass(p => !p)}>
                <Text style={{ color: C.muted, fontSize: 12 }}>{showPass ? 'ocultar' : 'mostrar'}</Text>
              </TouchableOpacity>
            </View>
          </View>

          <TouchableOpacity
            style={[s.btnLogin, loading && { opacity: 0.7 }]}
            onPress={handleLogin}
            disabled={loading}
            activeOpacity={0.8}
          >
            {loading
              ? <ActivityIndicator color="#fff" />
              : <Text style={s.btnLoginTxt}>Entrar →</Text>
            }
          </TouchableOpacity>
        </View>

        <TouchableOpacity style={s.backBtn} onPress={() => navigation.goBack()}>
          <Text style={s.backBtnTxt}>← Voltar ao portfólio</Text>
        </TouchableOpacity>

      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: C.bg },
  inner: { flex: 1, padding: 28, justifyContent: 'center' },

  logoWrap: { alignItems: 'center', marginBottom: 40 },
  logoIcon: {
    width: 72, height: 72, borderRadius: 20,
    backgroundColor: 'rgba(139,92,246,0.15)',
    borderWidth: 0.5, borderColor: 'rgba(139,92,246,0.4)',
    alignItems: 'center', justifyContent: 'center', marginBottom: 16,
  },
  logoIconTxt: { fontSize: 22, fontWeight: '800', color: C.violet },
  logoText: { fontSize: 26, fontWeight: '800', color: C.txt, marginBottom: 6 },
  logoSub: { fontSize: 12, color: C.muted, textAlign: 'center' },

  form: {
    backgroundColor: C.card, borderWidth: 0.5, borderColor: C.border,
    borderRadius: 16, padding: 24, marginBottom: 20,
  },
  fieldWrap: { marginBottom: 16 },
  fieldLabel: { fontSize: 11, fontWeight: '600', color: C.txt2, marginBottom: 7, letterSpacing: 0.4 },
  input: {
    backgroundColor: C.surface, borderWidth: 0.5, borderColor: C.border,
    borderRadius: 10, padding: 13, fontSize: 14, color: C.txt,
  },
  passwordWrap: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  eyeBtn: {
    backgroundColor: C.surface, borderWidth: 0.5, borderColor: C.border,
    borderRadius: 10, padding: 13,
  },
  btnLogin: {
    backgroundColor: C.vdark, borderRadius: 24,
    padding: 15, alignItems: 'center', marginTop: 4,
  },
  btnLoginTxt: { color: '#fff', fontSize: 15, fontWeight: '700' },

  backBtn: { alignItems: 'center', padding: 12 },
  backBtnTxt: { color: C.muted, fontSize: 13 },
});
