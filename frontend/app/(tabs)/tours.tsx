import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { lightColors } from '@/src/theme/colors';

export default function ToursScreen() {
  return (
    <View style={styles.container}>
      <Text style={styles.text}>Tours Screen - Coming Soon</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: lightColors.background,
    justifyContent: 'center',
    alignItems: 'center',
  },
  text: {
    fontSize: 18,
    color: lightColors.textSecondary,
  },
});