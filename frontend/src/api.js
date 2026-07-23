const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function planTrip(tripData) {
  const response = await fetch(`${API_BASE_URL}/api/plan-trip/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(tripData),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || 'Failed to calculate trip route and HOS logs.');
  }

  return data;
}
