import React, { useEffect, useState } from 'react';
import {
  View, Text, ScrollView, Image, TouchableOpacity,
  StyleSheet, ActivityIndicator, Linking, StatusBar,
  RefreshControl, Platform,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

const API = 'http://192.168.31.250:8000/api/v1';

const C = {
  bg: '#07071a', card: '#0d0d28', surface: '#111132',
  violet: '#8b5cf6', cyan: '#06b6d4', green: '#10b981',
  amber: '#f59e0b', red: '#ef4444',
  txt: '#f1f5f9', txt2: '#94a3b8', muted: '#475569',
  border: 'rgba(255,255,255,0.06)', borderHover: 'rgba(139,92,246,0.4)',
};

const ROLES = [
  { label: 'Desenvolvedor Python',          color: '#a78bfa', bg: 'rgba(139,92,246,0.12)',  border: 'rgba(139,92,246,0.25)' },
  { label: 'Analista de Infraestrutura de TI', color: '#22d3ee', bg: 'rgba(6,182,212,0.12)',   border: 'rgba(6,182,212,0.25)' },
  { label: 'Analista de Cibersegurança',    color: '#fbbf24', bg: 'rgba(245,158,11,0.12)',  border: 'rgba(245,158,11,0.25)' },
  { label: 'Pentester Red Team',            color: '#f87171', bg: 'rgba(239,68,68,0.12)',   border: 'rgba(239,68,68,0.25)' },
];

export default function PortfolioScreen({ navigation }) {
  const insets = useSafeAreaInsets();
  const [profile, setProfile] = useState(null);
  const [projects, setProjects] = useState([]);
  const [skills, setSkills] = useState([]);
  const [experiences, setExperiences] = useState([]);
  const [certs, setCerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchAll = async () => {
    try {
      const [p, proj, sk, exp] = await Promise.all([
        fetch(`${API}/profile/`).then(r => r.json()),
        fetch(`${API}/projects/?featured=1`).then(r => r.json()),
        fetch(`${API}/skills/`).then(r => r.json()),
        fetch(`${API}/experience/`).then(r => r.json()),
      ]);
      setProfile(p);
      setProjects(proj);
      setSkills(sk.skills || []);
      setCerts(sk.certifications || []);
      setExperiences(exp);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => { fetchAll(); }, []);

  if (loading) return (
    <View style={[s.container, { alignItems: 'center', justifyContent: 'center' }]}>
      <ActivityIndicator size="large" color={C.violet} />
    </View>
  );

  return (
    <View style={[s.container, { paddingTop: insets.top }]}>
      <StatusBar barStyle="light-content" backgroundColor={C.bg} />

      {/* Barra superior fixa */}
      <View style={s.topBar}>
        <Text style={s.topLogo}>Ed<Text style={{ color: C.violet }}>.</Text>Carlos</Text>
        <TouchableOpacity style={s.adminBtn} onPress={() => navigation.navigate('Login')}>
          <Text style={s.adminBtnTxt}>⚙ Admin</Text>
        </TouchableOpacity>
      </View>

      <ScrollView
        showsVerticalScrollIndicator={false}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => { setRefreshing(true); fetchAll(); }} tintColor={C.violet} />}
      >

        {/* ── HERO ── */}
        <View style={s.hero}>
          {/* Avatar */}
          <View style={s.avatarRing}>
            {profile?.profile_photo_url
              ? <Image source={{ uri: profile.profile_photo_url }} style={s.avatarPhoto} />
              : <View style={s.avatarInitials}>
                  <Text style={s.avatarInitialsTxt}>
                    {profile?.owner_name?.split(' ').map(w => w[0]).slice(0, 2).join('') || 'EC'}
                  </Text>
                </View>
            }
          </View>

          {/* Badge disponível */}
          {profile?.available_for_work && (
            <View style={s.availBadge}>
              <View style={s.availDot} />
              <Text style={s.availTxt}>Disponível para projetos</Text>
            </View>
          )}

          {/* Nome */}
          <Text style={s.heroName}>{profile?.owner_name}</Text>

          {/* Título profissional */}
          <Text style={s.heroSub}>{profile?.professional_title}</Text>

          {/* Chips de função */}
          <View style={s.rolesRow}>
            {ROLES.map((r, i) => (
              <React.Fragment key={i}>
                <View style={[s.roleChip, { backgroundColor: r.bg, borderColor: r.border }]}>
                  <View style={[s.roleDot, { backgroundColor: r.color }]} />
                  <Text style={[s.roleLabel, { color: r.color }]}>{r.label}</Text>
                </View>
                {i < ROLES.length - 1 && <Text style={s.roleSep}>,</Text>}
              </React.Fragment>
            ))}
          </View>

          {/* Botões */}
          <View style={s.heroBtns}>
            {profile?.github_url && (
              <TouchableOpacity style={s.btnOutline} onPress={() => Linking.openURL(profile.github_url)}>
                <Text style={s.btnOutlineTxt}>GitHub ↗</Text>
              </TouchableOpacity>
            )}
            {profile?.linkedin_url && (
              <TouchableOpacity style={s.btnOutline} onPress={() => Linking.openURL(profile.linkedin_url)}>
                <Text style={s.btnOutlineTxt}>LinkedIn ↗</Text>
              </TouchableOpacity>
            )}
          </View>
        </View>

        {/* ── STATS ── */}
        <View style={s.statsRow}>
          <View style={s.statItem}>
            <Text style={s.statNum}>{profile?.years_experience}<Text style={{ color: C.violet }}>+</Text></Text>
            <Text style={s.statLabel}>Anos de experiência</Text>
          </View>
          <View style={[s.statItem, s.statBorder]}>
            <Text style={s.statNum}>{profile?.projects_count}<Text style={{ color: C.violet }}>+</Text></Text>
            <Text style={s.statLabel}>Projetos entregues</Text>
          </View>
          <View style={[s.statItem, s.statBorder]}>
            <Text style={s.statNum}>{certs.length}<Text style={{ color: C.violet }}>x</Text></Text>
            <Text style={s.statLabel}>Certificações</Text>
          </View>
        </View>

        {/* ── PROJETOS ── */}
        <View style={s.section}>
          <View style={s.sectionHeader}>
            <Text style={s.sectionTag}>Projetos</Text>
            <View style={s.sectionLine} />
          </View>
          {projects.length === 0
            ? <Text style={s.empty}>Projetos em breve.</Text>
            : projects.map(proj => (
              <TouchableOpacity
                key={proj.id}
                style={s.projCard}
                onPress={() => proj.live_url ? Linking.openURL(proj.live_url) : proj.github_url ? Linking.openURL(proj.github_url) : null}
                activeOpacity={0.75}
              >
                <View style={s.projHeader}>
                  <Text style={s.projIcon}>
                    {proj.category === 'security' ? '🛡️' : proj.category === 'ai' ? '🤖' : proj.category === 'mobile' ? '📱' : proj.category === 'devops' ? '⚙️' : '💻'}
                  </Text>
                  <Text style={s.projArrow}>↗</Text>
                </View>
                <Text style={s.projName}>{proj.title}</Text>
                <Text style={s.projDesc}>{proj.short_description}</Text>
                <View style={s.projTags}>
                  {(proj.stack_list || []).slice(0, 4).map((tag, i) => (
                    <View key={i} style={s.projTag}><Text style={s.projTagTxt}>{tag}</Text></View>
                  ))}
                </View>
              </TouchableOpacity>
            ))
          }
        </View>

        {/* ── SKILLS ── */}
        <View style={[s.section, { backgroundColor: C.card, borderTopWidth: 0.5, borderBottomWidth: 0.5, borderColor: C.border }]}>
          <View style={s.sectionHeader}>
            <Text style={s.sectionTag}>Skills</Text>
            <View style={s.sectionLine} />
          </View>
          {skills.map(skill => {
            const barColor = skill.color === 'cyan' ? C.cyan : skill.color === 'green' ? C.green : skill.color === 'amber' ? C.amber : skill.color === 'pink' ? '#ec4899' : C.violet;
            return (
              <View key={skill.id} style={s.skillItem}>
                <View style={s.skillHeader}>
                  <Text style={s.skillName}>{skill.name}</Text>
                  <Text style={[s.skillPct, { color: barColor }]}>{skill.percentage}%</Text>
                </View>
                <View style={s.skillTrack}>
                  <View style={[s.skillFill, { width: `${skill.percentage}%`, backgroundColor: barColor }]} />
                </View>
              </View>
            );
          })}
        </View>

        {/* ── EXPERIÊNCIA ── */}
        <View style={s.section}>
          <View style={s.sectionHeader}>
            <Text style={s.sectionTag}>Experiência</Text>
            <View style={s.sectionLine} />
          </View>
          {experiences.map((exp, i) => (
            <View key={exp.id} style={s.tlItem}>
              <View style={s.tlSpine}>
                <View style={[s.tlDot, { backgroundColor: exp.color || C.violet }]} />
                {i < experiences.length - 1 && <View style={s.tlLine} />}
              </View>
              <View style={s.tlCard}>
                <Text style={s.tlRole}>{exp.role}</Text>
                <Text style={[s.tlCompany, { color: exp.color || C.violet }]}>{exp.company}</Text>
                <Text style={s.tlPeriod}>{exp.period}{exp.location ? ` · ${exp.location}` : ''}</Text>
                {exp.description ? <Text style={s.tlDesc}>{exp.description}</Text> : null}
              </View>
            </View>
          ))}
        </View>

        {/* ── CONTATO ── */}
        <View style={[s.section, { backgroundColor: C.card, borderTopWidth: 0.5, borderColor: C.border, paddingBottom: insets.bottom + 32 }]}>
          <View style={s.sectionHeader}>
            <Text style={s.sectionTag}>Contato</Text>
            <View style={s.sectionLine} />
          </View>
          {profile?.email && (
            <TouchableOpacity style={s.contactItem} onPress={() => Linking.openURL(`mailto:${profile.email}`)}>
              <Text style={s.contactIcon}>✉️</Text>
              <View>
                <Text style={s.contactLabel}>Email</Text>
                <Text style={s.contactVal}>{profile.email}</Text>
              </View>
            </TouchableOpacity>
          )}
          {profile?.github_url && (
            <TouchableOpacity style={s.contactItem} onPress={() => Linking.openURL(profile.github_url)}>
              <Text style={s.contactIcon}>GH</Text>
              <View>
                <Text style={s.contactLabel}>GitHub</Text>
                <Text style={s.contactVal}>{profile.github_url.replace('https://github.com/', '')}</Text>
              </View>
            </TouchableOpacity>
          )}
          {profile?.linkedin_url && (
            <TouchableOpacity style={s.contactItem} onPress={() => Linking.openURL(profile.linkedin_url)}>
              <Text style={[s.contactIcon, { color: '#60a5fa', backgroundColor: 'rgba(29,78,216,0.12)' }]}>in</Text>
              <View>
                <Text style={s.contactLabel}>LinkedIn</Text>
                <Text style={s.contactVal}>{profile.linkedin_url.replace('https://linkedin.com/in/', '').replace('https://www.linkedin.com/in/', '')}</Text>
              </View>
            </TouchableOpacity>
          )}
        </View>

      </ScrollView>
    </View>
  );
}

const s = StyleSheet.create({
  container: { flex: 1, backgroundColor: C.bg },

  topBar: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingHorizontal: 20, paddingVertical: 12, borderBottomWidth: 0.5, borderColor: C.border },
  topLogo: { fontSize: 16, fontWeight: '800', color: C.txt },
  adminBtn: { backgroundColor: 'rgba(139,92,246,0.12)', borderWidth: 0.5, borderColor: 'rgba(139,92,246,0.35)', paddingHorizontal: 14, paddingVertical: 7, borderRadius: 20 },
  adminBtnTxt: { color: C.violet, fontSize: 12, fontWeight: '600' },

  hero: { alignItems: 'center', paddingHorizontal: 24, paddingTop: 32, paddingBottom: 24 },
  avatarRing: { width: 140, height: 140, borderRadius: 70, borderWidth: 1.5, borderColor: C.borderHover, alignItems: 'center', justifyContent: 'center', marginBottom: 20 },
  avatarPhoto: { width: 122, height: 122, borderRadius: 61 },
  avatarInitials: { width: 122, height: 122, borderRadius: 61, backgroundColor: '#1e1b4b', alignItems: 'center', justifyContent: 'center' },
  avatarInitialsTxt: { fontSize: 32, fontWeight: '800', color: '#c4b5fd' },

  availBadge: { flexDirection: 'row', alignItems: 'center', gap: 7, backgroundColor: 'rgba(139,92,246,0.1)', borderWidth: 0.5, borderColor: 'rgba(139,92,246,0.3)', paddingHorizontal: 14, paddingVertical: 6, borderRadius: 20, marginBottom: 14 },
  availDot: { width: 7, height: 7, borderRadius: 4, backgroundColor: C.violet },
  availTxt: { fontSize: 12, color: C.violet, fontWeight: '500' },

  heroName: { fontSize: 30, fontWeight: '800', color: C.txt, textAlign: 'center', marginBottom: 6 },
  heroSub: { fontSize: 14, color: C.txt2, textAlign: 'center', marginBottom: 14, lineHeight: 21 },

  rolesRow: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center', gap: 6, marginBottom: 20 },
  roleChip: { flexDirection: 'row', alignItems: 'center', gap: 5, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, borderWidth: 0.5 },
  roleDot: { width: 6, height: 6, borderRadius: 3 },
  roleLabel: { fontSize: 11, fontWeight: '500' },
  roleSep: { color: C.muted, fontSize: 12 },

  heroBtns: { flexDirection: 'row', gap: 10 },
  btnOutline: { borderWidth: 0.5, borderColor: C.borderHover, paddingHorizontal: 18, paddingVertical: 10, borderRadius: 24 },
  btnOutlineTxt: { color: C.violet, fontSize: 13, fontWeight: '600' },

  statsRow: { flexDirection: 'row', borderTopWidth: 0.5, borderBottomWidth: 0.5, borderColor: C.border, backgroundColor: C.card },
  statItem: { flex: 1, alignItems: 'center', paddingVertical: 18 },
  statBorder: { borderLeftWidth: 0.5, borderColor: C.border },
  statNum: { fontSize: 24, fontWeight: '800', color: C.txt },
  statLabel: { fontSize: 10, color: C.muted, marginTop: 3, textAlign: 'center' },

  section: { padding: 24 },
  sectionHeader: { flexDirection: 'row', alignItems: 'center', gap: 12, marginBottom: 18 },
  sectionTag: { fontSize: 10, fontWeight: '700', color: C.violet, letterSpacing: 1.5, textTransform: 'uppercase' },
  sectionLine: { flex: 1, height: 0.5, backgroundColor: C.border },
  empty: { color: C.muted, fontSize: 13 },

  projCard: { backgroundColor: C.card, borderWidth: 0.5, borderColor: C.border, borderRadius: 12, padding: 16, marginBottom: 10 },
  projHeader: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 10 },
  projIcon: { fontSize: 20 },
  projArrow: { color: C.muted, fontSize: 16 },
  projName: { fontSize: 14, fontWeight: '700', color: C.txt, marginBottom: 5 },
  projDesc: { fontSize: 12, color: C.txt2, lineHeight: 18, marginBottom: 10 },
  projTags: { flexDirection: 'row', flexWrap: 'wrap', gap: 5 },
  projTag: { backgroundColor: 'rgba(139,92,246,0.1)', borderWidth: 0.5, borderColor: 'rgba(139,92,246,0.25)', paddingHorizontal: 8, paddingVertical: 3, borderRadius: 20 },
  projTagTxt: { fontSize: 10, color: C.violet, fontWeight: '500' },

  skillItem: { marginBottom: 16 },
  skillHeader: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 7 },
  skillName: { fontSize: 13, color: C.txt2 },
  skillPct: { fontSize: 12, fontWeight: '600' },
  skillTrack: { height: 4, backgroundColor: 'rgba(255,255,255,0.05)', borderRadius: 2, overflow: 'hidden' },
  skillFill: { height: '100%', borderRadius: 2 },

  tlItem: { flexDirection: 'row', gap: 14, marginBottom: 0 },
  tlSpine: { alignItems: 'center', paddingTop: 3 },
  tlDot: { width: 12, height: 12, borderRadius: 6 },
  tlLine: { flex: 1, width: 1, backgroundColor: C.border, minHeight: 24, marginTop: 4 },
  tlCard: { flex: 1, backgroundColor: C.card, borderWidth: 0.5, borderColor: C.border, borderRadius: 10, padding: 14, marginBottom: 12 },
  tlRole: { fontSize: 13, fontWeight: '700', color: C.txt, marginBottom: 3 },
  tlCompany: { fontSize: 12, fontWeight: '600', marginBottom: 3 },
  tlPeriod: { fontSize: 11, color: C.muted },
  tlDesc: { fontSize: 11, color: C.txt2, marginTop: 6, lineHeight: 17 },

  contactItem: { flexDirection: 'row', alignItems: 'center', gap: 14, backgroundColor: C.card, borderWidth: 0.5, borderColor: C.border, borderRadius: 10, padding: 14, marginBottom: 10 },
  contactIcon: { width: 36, height: 36, borderRadius: 8, backgroundColor: 'rgba(139,92,246,0.12)', textAlign: 'center', lineHeight: 36, fontSize: 16, color: C.violet, overflow: 'hidden' },
  contactLabel: { fontSize: 11, color: C.muted, marginBottom: 2 },
  contactVal: { fontSize: 13, color: C.txt },
});
