import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { lightColors } from '../../theme/colors';
import api from '../../services/api';
import { DashboardStats } from '../../types';

export default function DashboardScreen() {
  const [stats, setStats] = useState<DashboardStats>({
    total_tours: 0,
    running_tours: 0,
    completed_tours: 0,
    pending_payments: 0,
    today_expenses: 0,
    cash_balance: 0,
  });
  const [refreshing, setRefreshing] = useState(false);

  const fetchStats = async () => {
    try {
      const response = await api.get('/dashboard/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  useEffect(() => {
    fetchStats();
  }, []);

  const onRefresh = async () => {
    setRefreshing(true);
    await fetchStats();
    setRefreshing(false);
  };

  const StatCard = ({ icon, title, value, color }: any) => (
    <View style={[styles.card, { borderLeftColor: color, borderLeftWidth: 4 }]}>
      <View style={styles.cardHeader}>
        <Ionicons name={icon} size={24} color={color} />
        <Text style={styles.cardTitle}>{title}</Text>
      </View>
      <Text style={styles.cardValue}>{typeof value === 'number' && title.includes('₹') ? `₹${value.toFixed(2)}` : value}</Text>
    </View>
  );

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      <View style={styles.content}>
        <Text style={styles.headerTitle}>Dashboard</Text>
        
        <StatCard
          icon="car"
          title="Total Tours"
          value={stats.total_tours}
          color={lightColors.primary}
        />
        
        <StatCard
          icon="play-circle"
          title="Running Tours"
          value={stats.running_tours}
          color={lightColors.warning}
        />
        
        <StatCard
          icon="checkmark-circle"
          title="Completed Tours"
          value={stats.completed_tours}
          color={lightColors.success}
        />
        
        <StatCard
          icon="cash"
          title="Pending Payments ₹"
          value={stats.pending_payments}
          color={lightColors.error}
        />
        
        <StatCard
          icon="trending-down"
          title="Today's Expenses ₹"
          value={stats.today_expenses}
          color={lightColors.secondary}
        />
        
        <StatCard
          icon="wallet"
          title="Cash Balance ₹"
          value={stats.cash_balance}
          color={lightColors.info}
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
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: lightColors.text,
    marginBottom: 24,
  },
  card: {
    backgroundColor: lightColors.surface,
    borderRadius: 12,
    padding: 20,
    marginBottom: 16,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  cardHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  cardTitle: {
    fontSize: 16,
    color: lightColors.textSecondary,
    marginLeft: 12,
    fontWeight: '500',
  },
  cardValue: {
    fontSize: 32,
    fontWeight: 'bold',
    color: lightColors.text,
  },
});