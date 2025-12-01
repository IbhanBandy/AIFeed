import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  Image,
  ActivityIndicator,
  RefreshControl,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import axios from 'axios';
import Constants from 'expo-constants';

const API_URL = Constants.expoConfig?.extra?.EXPO_PUBLIC_BACKEND_URL || process.env.EXPO_PUBLIC_BACKEND_URL;

interface Creation {
  id: string;
  user_id: string;
  username: string;
  type: 'story' | 'poem' | 'art';
  prompt: string;
  theme: string;
  content: string;
  likes: string[];
  like_count: number;
  created_at: string;
}

export default function FeedScreen() {
  const { token, user } = useAuth();
  const [creations, setCreations] = useState<Creation[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadFeed();
  }, []);

  const loadFeed = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/feed`, {
        params: { skip: 0, limit: 50 },
      });
      setCreations(response.data);
    } catch (error) {
      console.error('Load feed error:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleLike = async (creationId: string) => {
    if (!token) return;

    const creation = creations.find((c) => c.id === creationId);
    if (!creation || !user) return;

    const isLiked = creation.likes.includes(user.id);

    try {
      if (isLiked) {
        await axios.delete(`${API_URL}/api/creations/${creationId}/like`, {
          headers: { Authorization: `Bearer ${token}` },
        });
      } else {
        await axios.post(
          `${API_URL}/api/creations/${creationId}/like`,
          {},
          {
            headers: { Authorization: `Bearer ${token}` },
          }
        );
      }

      // Update local state
      setCreations((prev) =>
        prev.map((c) => {
          if (c.id === creationId) {
            const newLikes = isLiked
              ? c.likes.filter((id) => id !== user.id)
              : [...c.likes, user.id];
            return {
              ...c,
              likes: newLikes,
              like_count: newLikes.length,
            };
          }
          return c;
        })
      );
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to like/unlike');
    }
  };

  const handleRemix = (creation: Creation) => {
    Alert.alert(
      'Remix Creation',
      `This will use the prompt: "${creation.prompt}" with theme: "${creation.theme}". Go to Create tab to remix!`,
      [{ text: 'OK' }]
    );
  };

  const renderCreation = ({ item }: { item: Creation }) => {
    const isLiked = user ? item.likes.includes(user.id) : false;

    return (
      <View style={styles.card}>
        <View style={styles.cardHeader}>
          <View style={styles.userInfo}>
            <View style={styles.avatar}>
              <Text style={styles.avatarText}>{item.username[0].toUpperCase()}</Text>
            </View>
            <View>
              <Text style={styles.username}>{item.username}</Text>
              <Text style={styles.theme}>{item.theme} • {item.type}</Text>
            </View>
          </View>
        </View>

        <View style={styles.content}>
          {item.type === 'art' ? (
            <Image
              source={{ uri: item.content }}
              style={styles.artImage}
              resizeMode="cover"
            />
          ) : (
            <Text style={styles.textContent} numberOfLines={10}>
              {item.content}
            </Text>
          )}
        </View>

        <View style={styles.cardFooter}>
          <TouchableOpacity
            style={styles.actionButton}
            onPress={() => handleLike(item.id)}
          >
            <Ionicons
              name={isLiked ? 'heart' : 'heart-outline'}
              size={24}
              color={isLiked ? '#E74C3C' : '#fff'}
            />
            <Text style={styles.actionText}>{item.like_count}</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.actionButton}
            onPress={() => handleRemix(item)}
          >
            <Ionicons name="refresh" size={24} color="#fff" />
            <Text style={styles.actionText}>Remix</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#4A90E2" />
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Feed</Text>
        <Text style={styles.subtitle}>Discover amazing AI creations</Text>
      </View>

      <FlatList
        data={creations}
        renderItem={renderCreation}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.list}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={() => {
              setRefreshing(true);
              loadFeed();
            }}
            tintColor="#4A90E2"
          />
        }
        ListEmptyComponent={
          <Text style={styles.emptyText}>No creations yet. Be the first to create!</Text>
        }
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0A0E27',
  },
  centerContainer: {
    flex: 1,
    backgroundColor: '#0A0E27',
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    padding: 20,
    paddingBottom: 12,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: 14,
    color: '#999',
  },
  list: {
    padding: 16,
  },
  card: {
    backgroundColor: '#1A1F3A',
    borderRadius: 16,
    marginBottom: 16,
    overflow: 'hidden',
  },
  cardHeader: {
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  userInfo: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  avatar: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#4A90E2',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  avatarText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },
  username: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
  },
  theme: {
    fontSize: 12,
    color: '#999',
    marginTop: 2,
  },
  content: {
    paddingHorizontal: 16,
    paddingBottom: 16,
  },
  artImage: {
    width: '100%',
    height: 300,
    borderRadius: 12,
  },
  textContent: {
    fontSize: 14,
    color: '#ccc',
    lineHeight: 22,
  },
  cardFooter: {
    flexDirection: 'row',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderTopWidth: 1,
    borderTopColor: '#2A3254',
  },
  actionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    marginRight: 24,
  },
  actionText: {
    color: '#fff',
    marginLeft: 8,
    fontSize: 14,
  },
  emptyText: {
    color: '#999',
    textAlign: 'center',
    marginTop: 40,
    fontSize: 16,
  },
});
