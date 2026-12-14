export async function fetchStatus(): Promise<string> {
  const response = await fetch('/status');
  return response.text();
}
