import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  TextInput,
  Modal,
  Alert,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { lightColors } from '../../theme/colors';
import api from '../../services/api';
import { Party } from '../../types';
import { STATUS_OPTIONS } from '../../constants';

export default function PartiesScreen() {
  const [parties, setParties] = useState<Party[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingParty, setEditingParty] = useState<Party | null>(null);
  const [formData, setFormData] = useState<Partial<Party>>({
    name: '',
    mobile: '',
    address: '',
    gst_no: '',
    opening_balance: 0,
    status: 'active',
  });

  useEffect(() => {
    fetchParties();
  }, []);

  const fetchParties = async () => {
    try {
      const response = await api.get('/parties');
      setParties(response.data);
    } catch (error) {
      console.error('Error fetching parties:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleOpenModal = (party?: Party) => {
    if (party) {
      setEditingParty(party);
      setFormData(party);
    } else {
      setEditingParty(null);
      setFormData({
        name: '',
        mobile: '',
        address: '',
        gst_no: '',
        opening_balance: 0,
        status: 'active',
      });
    }
    setModalVisible(true);
  };

  const handleSave = async () => {
    if (!formData.name || !formData.mobile) {
      Alert.alert('Error', 'Please fill required fields');
      return;
    }

    try {
      if (editingParty) {
        await api.put(`/parties/${editingParty.id}`, formData);
      } else {
        await api.post('/parties', formData);
      }
      setModalVisible(false);
      fetchParties();
      Alert.alert('Success', `Party ${editingParty ? 'updated' : 'created'} successfully`);
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to save party');
    }
  };

  const handleDelete = (party: Party) => {
    Alert.alert(
      'Confirm Delete',
      `Are you sure you want to delete ${party.name}?`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              await api.delete(`/parties/${party.id}`);
              fetchParties();
              Alert.alert('Success', 'Party deleted successfully');
            } catch (error: any) {
              Alert.alert('Error', error.response?.data?.detail || 'Failed to delete party');
            }
          },
        },
      ]
    );
  };

  const renderPartyItem = ({ item }: { item: Party }) => (
    <View style={styles.card}>
      <View style={styles.cardHeader}>
        <Text style={styles.cardTitle}>{item.name}</Text>
        <View style={styles.cardActions}>
          <TouchableOpacity onPress={() => handleOpenModal(item)} style={styles.iconButton}>
            <Ionicons name="pencil" size={20} color={lightColors.primary} />
          </TouchableOpacity>
          <TouchableOpacity onPress={() => handleDelete(item)} style={styles.iconButton}>
            <Ionicons name="trash" size={20} color={lightColors.error} />
          </TouchableOpacity>
        </View>
      </View>
      <Text style={styles.cardText}>Mobile: {item.mobile}</Text>
      <Text style={styles.cardText}>GST: {item.gst_no}</Text>
      <Text style={styles.cardText}>Address: {item.address}</Text>
      <Text style={styles.cardText}>Balance: ₹{item.opening_balance.toFixed(2)}</Text>
      <View style={[styles.statusBadge, { backgroundColor: item.status === 'active' ? lightColors.success : lightColors.error }]}>
        <Text style={styles.statusText}>{item.status.toUpperCase()}</Text>
      </View>
    </View>
  );

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Party Master</Text>
        <TouchableOpacity style={styles.addButton} onPress={() => handleOpenModal()}>
          <Ionicons name="add" size={24} color="#FFFFFF" />
        </TouchableOpacity>
      </View>

      <FlatList
        data={parties}
        renderItem={renderPartyItem}
        keyExtractor={(item) => item.id!}
        contentContainerStyle={styles.list}
        refreshing={loading}
        onRefresh={fetchParties}
      />

      <Modal visible={modalVisible} animationType="slide" transparent>
        <KeyboardAvoidingView
          behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
          style={styles.modalContainer}
        >
          <View style={styles.modalContent}>
            <ScrollView>
              <View style={styles.modalHeader}>
                <Text style={styles.modalTitle}>{editingParty ? 'Edit Party' : 'Add Party'}</Text>
                <TouchableOpacity onPress={() => setModalVisible(false)}>
                  <Ionicons name="close" size={24} color={lightColors.text} />
                </TouchableOpacity>
              </View>

              <View style={styles.inputGroup}>
                <Text style={styles.label}>Party Name *</Text>
                <TextInput
                  style={styles.input}
                  value={formData.name}
                  onChangeText={(text) => setFormData({ ...formData, name: text })}
                  placeholder="Enter party name"
                />
              </View>

              <View style={styles.inputGroup}>
                <Text style={styles.label}>Mobile *</Text>
                <TextInput
                  style={styles.input}
                  value={formData.mobile}
                  onChangeText={(text) => setFormData({ ...formData, mobile: text })}
                  placeholder="Enter mobile number"
                  keyboardType="phone-pad"
                />
              </View>

              <View style={styles.inputGroup}>
                <Text style={styles.label}>GST Number</Text>
                <TextInput
                  style={styles.input}
                  value={formData.gst_no}
                  onChangeText={(text) => setFormData({ ...formData, gst_no: text })}
                  placeholder="Enter GST number"
                />
              </View>

              <View style={styles.inputGroup}>
                <Text style={styles.label}>Address</Text>
                <TextInput
                  style={[styles.input, styles.textArea]}
                  value={formData.address}
                  onChangeText={(text) => setFormData({ ...formData, address: text })}
                  placeholder="Enter address"
                  multiline
                  numberOfLines={3}
                />
              </View>

              <View style={styles.inputGroup}>
                <Text style={styles.label}>Opening Balance</Text>
                <TextInput
                  style={styles.input}
                  value={formData.opening_balance?.toString()}
                  onChangeText={(text) => setFormData({ ...formData, opening_balance: parseFloat(text) || 0 })}
                  placeholder="Enter opening balance"
                  keyboardType="decimal-pad"
                />
              </View>

              <TouchableOpacity style={styles.saveButton} onPress={handleSave}>
                <Text style={styles.saveButtonText}>Save</Text>
              </TouchableOpacity>
            </ScrollView>
          </View>
        </KeyboardAvoidingView>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: lightColors.background,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    backgroundColor: lightColors.surface,
    borderBottomWidth: 1,
    borderBottomColor: lightColors.border,
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: lightColors.text,
  },
  addButton: {
    backgroundColor: lightColors.primary,
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
  },
  list: {
    padding: 16,
  },
  card: {
    backgroundColor: lightColors.surface,
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: lightColors.text,
    flex: 1,
  },
  cardActions: {
    flexDirection: 'row',
  },
  iconButton: {
    marginLeft: 12,
    padding: 4,
  },
  cardText: {
    fontSize: 14,
    color: lightColors.textSecondary,
    marginBottom: 4,
  },
  statusBadge: {
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 12,
    alignSelf: 'flex-start',
    marginTop: 8,
  },
  statusText: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#FFFFFF',
  },
  modalContainer: {
    flex: 1,
    justifyContent: 'flex-end',
    backgroundColor: 'rgba(0,0,0,0.5)',
  },
  modalContent: {
    backgroundColor: lightColors.surface,
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    padding: 20,
    maxHeight: '90%',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 24,
  },
  modalTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: lightColors.text,
  },
  inputGroup: {
    marginBottom: 16,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: lightColors.text,
    marginBottom: 8,
  },
  input: {
    backgroundColor: lightColors.background,
    borderWidth: 1,
    borderColor: lightColors.border,
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    color: lightColors.text,
  },
  textArea: {
    height: 80,
    textAlignVertical: 'top',
  },
  saveButton: {
    backgroundColor: lightColors.primary,
    borderRadius: 8,
    padding: 16,
    alignItems: 'center',
    marginTop: 8,
  },
  saveButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
});