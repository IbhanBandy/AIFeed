import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  Image,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import axios from 'axios';
import Constants from 'expo-constants';

const API_URL = Constants.expoConfig?.extra?.EXPO_PUBLIC_BACKEND_URL || process.env.EXPO_PUBLIC_BACKEND_URL;

interface Creation {
  id: string;
  type: 'story' | 'poem' | 'art';
  prompt: string;
  theme: string;
  content: string;
  like_count: number;
  created_at: string;
}

export default function ProfileScreen() {
  const { user, logout, token } = useAuth();
  const router = useRouter();
  const [creations, setCreations] = useState<Creation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user) {
      loadUserCreations();
    }
  }, [user]);

  const loadUserCreations = async () => {
    if (!user) return;

    try {
      const response = await axios.get(`${API_URL}/api/creations/user/${user.id}`);
      setCreations(response.data);
    } catch (error) {
      console.error('Load user creations error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    Alert.alert('Logout', 'Are you sure you want to logout?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Logout',
        style: 'destructive',
        onPress: async () => {
          await logout();
          router.replace('/auth');
        },
      },
    ]);
  };

  const renderCreation = ({ item }: { item: Creation }) => (
    <View style={styles.creationCard}>
      {item.type === 'art' ? (
        <Image source={{ uri: item.content }} style={styles.creationImage} resizeMode="cover" />
      ) : (
        <Text style={styles.creationText} numberOfLines={4}>
          {item.content}
        </Text>
      )}
      <View style={styles.creationFooter}>
        <Text style={styles.creationType}>{item.type.toUpperCase()}</Text>
        <View style={styles.likes}>
          <Ionicons name="heart" size={16} color="#E74C3C" />
          <Text style={styles.likeCount}>{item.like_count}</Text>
        </View>
      </View>
    </View>
  );

  if (!user) {
    return null;
  }

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <View style={styles.profileInfo}>
          <View style={styles.avatar}>
            <Text style={styles.avatarText}>{user.username[0].toUpperCase()}</Text>
          </View>
          <View style={styles.userDetails}>
            <Text style={styles.username}>{user.username}</Text>
            <Text style={styles.email}>{user.email}</Text>
          </View>
        </View>
        <TouchableOpacity style={styles.logoutButton} onPress={handleLogout}>
          <Ionicons name="log-out-outline" size={24} color="#E74C3C" />
        </TouchableOpacity>
      </View>

      <View style={styles.stats}>
        <View style={styles.statItem}>
          <Text style={styles.statValue}>{creations.length}</Text>
          <Text style={styles.statLabel}>Creations</Text>
        </View>
        <View style={styles.statDivider} />
        <View style={styles.statItem}>
          <Text style={styles.statValue}>
            {creations.reduce((sum, c) => sum + c.like_count, 0)}
          </Text>
          <Text style={styles.statLabel}>Total Likes</Text>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Your Creations</Text>
      </View>

      {loading ? (
        <View style={styles.centerContainer}>
          <ActivityIndicator size="large" color="#4A90E2" />
        </View>
      ) : (
        <FlatList
          data={creations}
          renderItem={renderCreation}
          keyExtractor={(item) => item.id}
          numColumns={2}
          contentContainerStyle={styles.grid}
          ListEmptyComponent={
            <Text style={styles.emptyText}>No creations yet. Start creating!</Text>
          }
        />
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0A0E27',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
  },
  profileInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  avatar: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: '#4A90E2',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 16,
  },
  avatarText: {
    color: '#fff',
    fontSize: 28,
    fontWeight: 'bold',
  },
  userDetails: {
    flex: 1,
  },
  username: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  email: {
    fontSize: 14,
    color: '#999',
    marginTop: 4,
  },
  logoutButton: {
    padding: 8,
  },
  stats: {
    flexDirection: 'row',
    backgroundColor: '#1A1F3A',
    marginHorizontal: 20,
    borderRadius: 16,
    padding: 20,
    marginBottom: 20,
  },
  statItem: {
    flex: 1,
    alignItems: 'center',
  },
  statDivider: {
    width: 1,
    backgroundColor: '#2A3254',
  },
  statValue: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  statLabel: {
    fontSize: 14,
    color: '#999',
    marginTop: 4,
  },
  section: {
    paddingHorizontal: 20,
    marginBottom: 12,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#fff',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  grid: {
    paddingHorizontal: 16,
  },
  creationCard: {
    flex: 1,
    backgroundColor: '#1A1F3A',
    borderRadius: 12,
    margin: 4,
    overflow: 'hidden',
  },
  creationImage: {
    width: '100%',
    height: 150,
  },
  creationText: {
    padding: 12,
    fontSize: 12,
    color: '#ccc',
    height: 150,
  },
  creationFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 8,
    borderTopWidth: 1,
    borderTopColor: '#2A3254',
  },
  creationType: {
    fontSize: 10,
    fontWeight: '600',
    color: '#4A90E2',
  },
  likes: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  likeCount: {
    color: '#fff',
    fontSize: 12,
    marginLeft: 4,
  },
  emptyText: {
    color: '#999',
    textAlign: 'center',
    marginTop: 40,
    fontSize: 16,
  },
});
