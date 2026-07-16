import PartiesScreen from '@/src/screens/masters/PartiesScreen';
import { Stack } from 'expo-router';
import { lightColors } from '@/src/theme/colors';

export default function PartiesPage() {
  return (
    <>
      <Stack.Screen 
        options={{
          headerShown: true,
          title: 'Parties',
          headerStyle: { backgroundColor: lightColors.primary },
          headerTintColor: '#FFFFFF',
        }} 
      />
      <PartiesScreen />
    </>
  );
}