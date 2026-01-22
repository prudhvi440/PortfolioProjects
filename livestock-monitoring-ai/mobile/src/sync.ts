export type SensorReading = {
  livestockId: string;
  recordedAt: string;
  temperatureC?: number;
  heartRateBpm?: number;
  latitude?: number;
  longitude?: number;
  source?: string;
};

type PendingPayload = {
  id: string;
  payload: SensorReading;
};

const pending: PendingPayload[] = [];

export function cacheReading(reading: SensorReading): void {
  pending.push({ id: crypto.randomUUID(), payload: reading });
}

export async function syncPending(
  isOnline: boolean,
  postVitals: (payload: SensorReading) => Promise<void>
): Promise<void> {
  if (!isOnline) {
    return;
  }

  const queue = [...pending];
  for (const item of queue) {
    await postVitals(item.payload);
    const index = pending.findIndex((entry) => entry.id === item.id);
    if (index >= 0) {
      pending.splice(index, 1);
    }
  }
}
