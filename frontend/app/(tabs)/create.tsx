import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  ActivityIndicator,
  Alert,
  KeyboardAvoidingView,
  Platform,
  Image,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useAuth } from '../../contexts/AuthContext';
import { THEMES, CONTENT_TYPES } from '../../constants/themes';
import axios from 'axios';
import Constants from 'expo-constants';

const API_URL = Constants.expoConfig?.extra?.EXPO_PUBLIC_BACKEND_URL || process.env.EXPO_PUBLIC_BACKEND_URL;

export default function CreateScreen() {
  const { token } = useAuth();
  const [selectedType, setSelectedType] = useState('story');
  const [selectedTheme, setSelectedTheme] = useState(THEMES[0].name);
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleCreate = async () => {
    if (!prompt.trim()) {
      Alert.alert('Error', 'Please enter a prompt');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post(
        `${API_URL}/api/create`,
        {
          content_type: selectedType,
          prompt: prompt.trim(),
          theme: selectedTheme,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (response.data.success) {
        setResult(response.data.creation);
        setPrompt('');
        Alert.alert('Success', 'Your creation is ready! Check the Feed to see it.');
      } else {
        Alert.alert('Error', response.data.message || 'Failed to create content');
      }
    } catch (error: any) {
      console.error('Create error:', error);
      Alert.alert('Error', error.response?.data?.detail || 'Failed to create content');
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.container}
      >
        <ScrollView contentContainerStyle={styles.scrollContent}>
          <Text style={styles.title}>Create with AI</Text>
          <Text style={styles.subtitle}>Choose your content type and theme</Text>

          {/* Content Type Selection */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Content Type</Text>
            <View style={styles.typeContainer}>
              {CONTENT_TYPES.map((type) => (
                <TouchableOpacity
                  key={type.id}
                  style={[
                    styles.typeCard,
                    selectedType === type.id && styles.typeCardSelected,
                  ]}
                  onPress={() => setSelectedType(type.id)}
                >
                  <Text style={styles.typeIcon}>{type.icon}</Text>
                  <Text style={styles.typeName}>{type.name}</Text>
                  <Text style={styles.typeDesc}>{type.description}</Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>

          {/* Theme Selection */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Theme</Text>
            <ScrollView horizontal showsHorizontalScrollIndicator={false}>
              {THEMES.map((theme) => (
                <TouchableOpacity
                  key={theme.id}
                  style={[
                    styles.themeCard,
                    selectedTheme === theme.name && styles.themeCardSelected,
                    { borderColor: theme.color },
                  ]}
                  onPress={() => setSelectedTheme(theme.name)}
                >
                  <Text style={styles.themeEmoji}>{theme.emoji}</Text>
                  <Text style={styles.themeName}>{theme.name}</Text>
                </TouchableOpacity>
              ))}
            </ScrollView>
          </View>

          {/* Prompt Input */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Your Prompt</Text>
            <TextInput
              style={styles.promptInput}
              placeholder="Describe what you want to create..."
              placeholderTextColor="#666"
              value={prompt}
              onChangeText={setPrompt}
              multiline
              numberOfLines={4}
              textAlignVertical="top"
            />
          </View>

          {/* Create Button */}
          <TouchableOpacity
            style={[styles.createButton, loading && styles.buttonDisabled]}
            onPress={handleCreate}
            disabled={loading}
          >
            {loading ? (
              <ActivityIndicator color="#fff" />
            ) : (
              <Text style={styles.createButtonText}>Create</Text>
            )}
          </TouchableOpacity>

          {/* Result Preview */}
          {result && (
            <View style={styles.resultContainer}>
              <Text style={styles.resultTitle}>Your Creation</Text>
              {result.type === 'art' ? (
                <Image
                  source={{ uri: result.content }}
                  style={styles.resultImage}
                  resizeMode="contain"
                />
              ) : (
                <Text style={styles.resultText}>{result.content}</Text>
              )}
            </View>
          )}
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0A0E27',
  },
  scrollContent: {
    padding: 20,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#999',
    marginBottom: 24,
  },
  section: {
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 12,
  },
  typeContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  typeCard: {
    flex: 1,
    backgroundColor: '#1A1F3A',
    borderRadius: 12,
    padding: 16,
    marginHorizontal: 4,
    alignItems: 'center',
    borderWidth: 2,
    borderColor: '#2A3254',
  },
  typeCardSelected: {
    borderColor: '#4A90E2',
    backgroundColor: '#1E2847',
  },
  typeIcon: {
    fontSize: 32,
    marginBottom: 8,
  },
  typeName: {
    fontSize: 14,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 4,
  },
  typeDesc: {
    fontSize: 10,
    color: '#666',
    textAlign: 'center',
  },
  themeCard: {
    backgroundColor: '#1A1F3A',
    borderRadius: 12,
    padding: 12,
    marginRight: 12,
    alignItems: 'center',
    minWidth: 100,
    borderWidth: 2,
    borderColor: '#2A3254',
  },
  themeCardSelected: {
    backgroundColor: '#1E2847',
  },
  themeEmoji: {
    fontSize: 28,
    marginBottom: 8,
  },
  themeName: {
    fontSize: 12,
    color: '#fff',
    textAlign: 'center',
  },
  promptInput: {
    backgroundColor: '#1A1F3A',
    borderRadius: 12,
    padding: 16,
    color: '#fff',
    fontSize: 16,
    borderWidth: 1,
    borderColor: '#2A3254',
    minHeight: 100,
  },
  createButton: {
    backgroundColor: '#4A90E2',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    marginTop: 8,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  createButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },
  resultContainer: {
    backgroundColor: '#1A1F3A',
    borderRadius: 12,
    padding: 16,
    marginTop: 24,
  },
  resultTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 12,
  },
  resultText: {
    fontSize: 14,
    color: '#ccc',
    lineHeight: 22,
  },
  resultImage: {
    width: '100%',
    height: 300,
    borderRadius: 8,
  },
});
