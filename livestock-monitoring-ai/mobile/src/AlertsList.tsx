import React from "react";
import { FlatList, StyleSheet, Text, View } from "react-native";

const alerts = [
  {
    id: "1",
    type: "low_activity",
    message: "Goat #12 activity dropped",
    severity: "medium",
  },
  {
    id: "2",
    type: "crowding_risk",
    message: "Barn 1 crowding spike",
    severity: "high",
  },
];

export function AlertsList() {
  return (
    <FlatList
      data={alerts}
      keyExtractor={(item) => item.id}
      renderItem={({ item }) => (
        <View style={styles.card}>
          <Text style={styles.alertType}>{item.type}</Text>
          <Text style={styles.alertMessage}>{item.message}</Text>
          <Text style={styles.alertSeverity}>{item.severity}</Text>
        </View>
      )}
    />
  );
}

const styles = StyleSheet.create({
  card: {
    padding: 12,
    borderRadius: 12,
    backgroundColor: "#1E293B",
    marginBottom: 8,
  },
  alertType: {
    color: "#38BDF8",
    fontWeight: "600",
  },
  alertMessage: {
    color: "#F8FAFC",
    marginTop: 4,
  },
  alertSeverity: {
    color: "#F97316",
    marginTop: 4,
  },
});
