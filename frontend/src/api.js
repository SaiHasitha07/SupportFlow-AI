import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 90000,
});

export async function sendMessage(message) {
  const query = message.trim();

  if (!query || Array.from(query).length > 4000) {
    throw new Error("Enter a message between 1 and 4,000 characters.");
  }

  const { data } = await api.post("/chat", { query });

  if (
    typeof data?.message !== "string" ||
    typeof data.intent !== "string" ||
    typeof data.escalate !== "boolean"
  ) {
    throw new Error("Unexpected response from SupportFlow.");
  }

  return data;
}
