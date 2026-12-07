import React, { useEffect, useState } from 'react';
import {
  View, Text, ScrollView, TouchableOpacity, StyleSheet,
  ActivityIndicator, Alert, Linking,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API = 'http://192.168.31.250:8000/api/v1';

const C = {
  bg: '#07071a', card: '#0d0d28', violet: '#8b5cf6',
  cyan: '#06b6d4', green: '#10b981', amber: '#f59e0b', red: '#f87171',
  txt: '#f1f5f9', txt2: '#94a3b8', muted: '#475569',
  border: 'rgba(255,255,255,0.06)',
};

export default function AdminScreen({ navigation, route }) {
  const insets = useSafeAreaInsets();
  const [token, setToken] = useState(route.params?.token || null);
  const [tab, setTab] = useState('dashboard'); // 'dashboard' | 'messages'
  const [analytics, setAnalytics] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [msgLoading, setMsgLoading] = useState(false);
  const [expanded, setExpanded] = useState(null);

  useEffect(() => {
    AsyncStorage.getItem('admin_token').then(t => {
      const tkn = route.params?.token || t;
      if (tkn) { setToken(tkn); fetchAnalytics(tkn); }
      else { navigation.replace('Login'); }
    });
  }, []);

  const authHeaders = (tkn) => ({ Authorization: `Token ${tkn || token}` });

  const fetchAnalytics = async (tkn) => {
    setLoading(true);
    try {
      const res = await fetch(`${API}/analytics/`, { headers: authHeaders(tkn) });
      if (res.status === 401) { await AsyncStorage.removeItem('admin_token'); navigation.replace('Login'); return; }
      setAnalytics(await res.json());
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  };

  const fetchMessages = async () => {
    setMsgLoading(true);
    try {
      const res = await fetch(`${API}/messages/`, { headers: authHeaders() });
      if (res.ok) setMessages(await res.json());
    } catch (e) { console.error(e); }
    finally { setMsgLoading(false); }
  };

  const markRead = async (id) => {
    try {
      await fetch(`${API}/messages/${id}/read/`, { method: 'POST', headers: authHeaders() });
      setMessages(prev => prev.map(m => m.id === id ? { ...m, read: true } : m));
    } catch (e) {}
  };

  const switchTab = (t) => {
    setTab(t);
    if (t === 'messages' && messages.length === 0) fetchMessages();
  };

  const handleLogout = async () => {
    await AsyncStorage.removeItem('admin_token');
    navigation.replace('Login');
  };

  const unread = messages.filter(m => !m.read).length;

  return (
    <View style={[s.container, { paddingTop: insets.top }]}>
      {/* ── Header ── */}
      <View style={s.header}>
        <Text style={s.headerTitle}>Painel Admin</Text>
        <TouchableOpacity onPress={handleLogout} style={s.logoutBtn}>
          <Text style={{ color: C.red, fontSize: 13, fontWeight: '600' }}>Sair</Text>
        </TouchableOpacity>
      </View>

      {/* ── Tabs ── */}
      <View style={s.tabs}>
        <TouchableOpacity style={[s.tab, tab === 'dashboard' && s.tabActive]} onPress={() => switchTab('dashboard')}>
          <Text style={[s.tabTxt, tab === 'dashboard' && s.tabTxtActive]}>Dashboard</Text>
        </TouchableOpacity>
        <TouchableOpacity style={[s.tab, tab === 'messages' && s.tabActive]} onPress={() => switchTab('messages')}>
          <Text style={[s.tabTxt, tab === 'messages' && s.tabTxtActive]}>
            Mensagens{unread > 0 ? ` (${unread})` : ''}
          </Text>
        </TouchableOpacity>
      </View>

      {/* ── Dashboard tab ── */}
      {tab === 'dashboard' && (
        loading
          ? <View style={s.center}><ActivityIndicator size="large" color={C.violet} /></View>
          : <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={s.scroll}>
              <View style={s.metricsGrid}>
                <Metric label="Visitantes únicos" value={analytics?.unique_visitors_30d ?? 0} color={C.violet} sub="30 dias" />
                <Metric label="Visualizações" value={analytics?.total_views_30d ?? 0} color={C.cyan} sub="30 dias" />
                <Metric label="Hoje" value={analytics?.today_views ?? 0} color={C.green} sub="visualizações" />
                <Metric label="Países" value={analytics?.countries?.length ?? 0} color={C.amber} sub="detectados" />
              </View>

              <Panel title="Páginas mais acessadas">
                {(analytics?.top_pages || []).map((p, i) => (
                  <View key={i} style={s.row}>
                    <Text style={s.rowLabel} numberOfLines={1}>{p.path}</Text>
                    <Text style={s.rowVal}>{p.count}</Text>
                  </View>
                ))}
              </Panel>

              <Panel title="Dispositivos">
                {(analytics?.devices || []).map((d, i) => (
                  <View key={i} style={s.deviceRow}>
                    <Text style={s.deviceLabel}>{d.device_type || 'outro'}</Text>
                    <View style={s.barWrap}>
                      <View style={[s.bar, { width: `${Math.min(d.count, 100)}%` }]} />
                    </View>
                    <Text style={s.deviceCount}>{d.count}</Text>
                  </View>
                ))}
              </Panel>

              <Panel title="Países">
                {(analytics?.countries || []).map((c, i) => (
                  <View key={i} style={s.row}>
                    <Text style={s.rowLabel}>{c.country || 'Desconhecido'}</Text>
                    <Text style={[s.rowVal, { color: C.cyan }]}>{c.count}</Text>
                  </View>
                ))}
                {!analytics?.countries?.length && <Text style={s.empty}>Nenhum dado ainda.</Text>}
              </Panel>

              <TouchableOpacity style={s.refreshBtn} onPress={() => fetchAnalytics(token)}>
                <Text style={s.refreshTxt}>Atualizar dados ↺</Text>
              </TouchableOpacity>
            </ScrollView>
      )}

      {/* ── Messages tab ── */}
      {tab === 'messages' && (
        msgLoading
          ? <View style={s.center}><ActivityIndicator size="large" color={C.violet} /></View>
          : <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={s.scroll}>
              {messages.length === 0 && (
                <View style={s.center}>
                  <Text style={s.empty}>Nenhuma mensagem recebida ainda.</Text>
                </View>
              )}
              {messages.map(msg => (
                <TouchableOpacity
                  key={msg.id}
                  style={[s.msgCard, !msg.read && s.msgUnread]}
                  onPress={() => {
                    setExpanded(expanded === msg.id ? null : msg.id);
                    if (!msg.read) markRead(msg.id);
                  }}
                  activeOpacity={0.85}
                >
                  <View style={s.msgHeader}>
                    <View style={{ flex: 1 }}>
                      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                        {!msg.read && <View style={s.unreadDot} />}
                        <Text style={s.msgName}>{msg.name}</Text>
                      </View>
                      <Text style={s.msgSubject} numberOfLines={1}>{msg.subject}</Text>
                    </View>
                    <View style={{ alignItems: 'flex-end' }}>
                      <Text style={s.msgDate}>{msg.created_at}</Text>
                      <Text style={s.msgChevron}>{expanded === msg.id ? '▲' : '▼'}</Text>
                    </View>
                  </View>

                  {expanded === msg.id && (
                    <View style={s.msgBody}>
                      <Text style={s.msgBodyTxt}>{msg.message}</Text>
                      <TouchableOpacity
                        style={s.replyBtn}
                        onPress={() => Linking.openURL(`mailto:${msg.email}?subject=Re: ${msg.subject}`)}
                      >
                        <Text style={s.replyTxt}>✉ Responder por email</Text>
                      </TouchableOpacity>
                    </View>
                  )}
                </TouchableOpacity>
              ))}

              <TouchableOpacity style={s.refreshBtn} onPress={fetchMessages}>
                <Text style={s.refreshTxt}>Atualizar ↺</Text>
              </TouchableOpacity>
            </ScrollView>
      )}
    </View>
  );
}

function Metric({ label, value, color, sub }) {
  return (
    <View style={s.metricCard}>
      <Text style={s.metricLabel}>{label}</Text>
      <Text style={[s.metricValue, { color }]}>{value}</Text>
      <Text style={s.metricSub}>{sub}</Text>
    </View>
  );
}

function Panel({ title, children }) {
  return (
    <View style={s.panel}>
      <Text style={s.panelTitle}>{title}</Text>
      {children}
    </View>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: C.bg },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', paddingTop: 60 },
  scroll: { padding: 16, paddingBottom: 40 },

  header: {
    flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center',
    paddingHorizontal: 20, paddingVertical: 14,
    borderBottomWidth: 0.5, borderColor: C.border,
  },
  headerTitle: { fontSize: 20, fontWeight: '800', color: C.txt },
  logoutBtn: { padding: 6 },

  tabs: {
    flexDirection: 'row',
    borderBottomWidth: 0.5, borderColor: C.border,
    paddingHorizontal: 16,
  },
  tab: { paddingVertical: 12, paddingHorizontal: 14, marginRight: 4 },
  tabActive: { borderBottomWidth: 2, borderColor: C.violet },
  tabTxt: { fontSize: 13, color: C.muted, fontWeight: '500' },
  tabTxtActive: { color: C.violet, fontWeight: '700' },

  metricsGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 10, marginBottom: 14 },
  metricCard: {
    flex: 1, minWidth: '45%', backgroundColor: C.card,
    borderWidth: 0.5, borderColor: C.border, borderRadius: 12, padding: 14,
  },
  metricLabel: { fontSize: 10, color: C.muted, marginBottom: 4 },
  metricValue: { fontSize: 26, fontWeight: '800' },
  metricSub: { fontSize: 10, color: C.muted, marginTop: 2 },

  panel: {
    backgroundColor: C.card, borderWidth: 0.5, borderColor: C.border,
    borderRadius: 12, padding: 16, marginBottom: 12,
  },
  panelTitle: {
    fontSize: 10, fontWeight: '700', color: C.muted,
    letterSpacing: 1, textTransform: 'uppercase', marginBottom: 12,
  },

  row: {
    flexDirection: 'row', justifyContent: 'space-between',
    paddingVertical: 7, borderBottomWidth: 0.5, borderColor: C.border,
  },
  rowLabel: { fontSize: 12, color: C.txt2, flex: 1, fontFamily: 'monospace' },
  rowVal: { fontSize: 12, fontWeight: '700', color: C.violet, marginLeft: 8 },

  deviceRow: { flexDirection: 'row', alignItems: 'center', gap: 10, marginBottom: 10 },
  deviceLabel: { fontSize: 12, color: C.txt2, width: 70 },
  barWrap: {
    flex: 1, backgroundColor: 'rgba(255,255,255,0.05)',
    borderRadius: 2, height: 4, overflow: 'hidden',
  },
  bar: { height: '100%', backgroundColor: C.violet, borderRadius: 2 },
  deviceCount: { fontSize: 11, color: C.muted, width: 28, textAlign: 'right' },

  refreshBtn: {
    backgroundColor: 'rgba(139,92,246,0.1)', borderWidth: 0.5,
    borderColor: 'rgba(139,92,246,0.3)', padding: 14,
    borderRadius: 12, alignItems: 'center', marginBottom: 8,
  },
  refreshTxt: { color: C.violet, fontSize: 13, fontWeight: '600' },

  // Messages
  msgCard: {
    backgroundColor: C.card, borderWidth: 0.5, borderColor: C.border,
    borderRadius: 12, padding: 16, marginBottom: 10,
  },
  msgUnread: { borderColor: 'rgba(139,92,246,0.4)' },
  msgHeader: { flexDirection: 'row', gap: 10 },
  unreadDot: {
    width: 7, height: 7, borderRadius: 4,
    backgroundColor: C.violet, marginTop: 3,
  },
  msgName: { fontSize: 14, fontWeight: '700', color: C.txt },
  msgSubject: { fontSize: 12, color: C.txt2, marginTop: 2 },
  msgDate: { fontSize: 10, color: C.muted },
  msgChevron: { fontSize: 10, color: C.muted, marginTop: 6 },
  msgBody: {
    marginTop: 14, paddingTop: 14,
    borderTopWidth: 0.5, borderColor: C.border,
  },
  msgBodyTxt: { fontSize: 13, color: C.txt2, lineHeight: 20 },
  replyBtn: {
    marginTop: 12, alignSelf: 'flex-start',
    backgroundColor: 'rgba(139,92,246,0.12)',
    borderWidth: 0.5, borderColor: 'rgba(139,92,246,0.3)',
    paddingHorizontal: 14, paddingVertical: 8, borderRadius: 8,
  },
  replyTxt: { color: C.violet, fontSize: 12, fontWeight: '600' },
  empty: { fontSize: 13, color: C.muted },
});
