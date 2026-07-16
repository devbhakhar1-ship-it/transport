import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { lightColors } from '@/src/theme/colors';

export default function MastersScreen() {
  const router = useRouter();

  const MasterCard = ({ icon, title, route }: any) => (
    <TouchableOpacity
      style={styles.card}
      onPress={() => router.push(route)}
    >
      <Ionicons name={icon} size={40} color={lightColors.primary} />
      <Text style={styles.cardTitle}>{title}</Text>
      <Ionicons name="chevron-forward" size={24} color={lightColors.textSecondary} />
    </TouchableOpacity>
  );

  return (
    <ScrollView style={styles.container}>
      <View style={styles.content}>
        <MasterCard
          icon="people-outline"
          title="Party Master"
          route="/parties"
        />
        <MasterCard
          icon="car-outline"
          title="Vehicle Master"
          route="/vehicles"
        />
        <MasterCard
          icon="person-outline"
          title="Driver Master"
          route="/drivers"
        />
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: lightColors.background,
  },
  content: {
    padding: 16,
  },
  card: {
    backgroundColor: lightColors.surface,
    borderRadius: 12,
    padding: 24,
    marginBottom: 16,
    flexDirection: 'row',
    alignItems: 'center',
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: lightColors.text,
    flex: 1,
    marginLeft: 16,
  },
});