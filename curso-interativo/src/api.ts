const KEY = "curso-python:progresso";
const KEY_UPDATED = "curso-python:progresso-atualizado-em";
export const api = {
  async getProgress(_args: Record<string, never>): Promise<{ stateJson: string | null; updatedAt: string | null }> {
    return { stateJson: localStorage.getItem(KEY), updatedAt: localStorage.getItem(KEY_UPDATED) };
  },
  async saveProgress(args: { stateJson: string }): Promise<{ updatedAt: string }> {
    if (args.stateJson.length < 2 || args.stateJson.length > 2_000_000) throw new Error("stateJson fora do limite");
    const now = new Date().toISOString();
    localStorage.setItem(KEY, args.stateJson); localStorage.setItem(KEY_UPDATED, now);
    return { updatedAt: now };
  },
  async resetProgress(_args: Record<string, never>): Promise<{ ok: boolean }> {
    localStorage.removeItem(KEY); localStorage.removeItem(KEY_UPDATED); return { ok: true };
  },
};
