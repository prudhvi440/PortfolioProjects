import React from "react";
import { StyleSheet, Text, View } from "react-native";

export function FarmMap() {
  return (
    <View style={styles.mapShell}>
      <Text style={styles.mapText}>Map placeholder (integrate MapView)</Text>
      <View style={styles.marker}>
        <Text style={styles.markerText}>Goat #12</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  mapShell: {
    height: 220,
    borderRadius: 16,
    backgroundColor: "#0B1220",
    borderWidth: 1,
    borderColor: "#334155",
    justifyContent: "center",
    alignItems: "center",
  },
  mapText: {
    color: "#94A3B8",
    marginBottom: 12,
  },
  marker: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 999,
    backgroundColor: "#22C55E",
  },
  markerText: {
    color: "#0F172A",
    fontWeight: "600",
  },
});
