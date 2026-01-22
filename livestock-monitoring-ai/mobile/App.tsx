import React from "react";
import { SafeAreaView, StyleSheet, Text, View } from "react-native";
import { AlertsList } from "./src/AlertsList";
import { FarmMap } from "./src/FarmMap";

export default function App() {
  return (
    <SafeAreaView style={styles.container}>
      <Text style={styles.title}>FarmVision Dashboard</Text>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Active Alerts</Text>
        <AlertsList />
      </View>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Animal Locations</Text>
        <FarmMap />
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 16,
    backgroundColor: "#0F172A",
  },
  title: {
    fontSize: 22,
    fontWeight: "700",
    color: "#F8FAFC",
    marginBottom: 12,
  },
  section: {
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: "600",
    color: "#E2E8F0",
    marginBottom: 8,
  },
});
