import apiClient from "./client";

export interface ReferenceItem {
  id: string;
  name: string;
  description?: string | null;
  category?: string;
  rank?: number;
}

export const referenceDataApi = {
  async getIssueTypes(): Promise<ReferenceItem[]> {
    const response = await apiClient.get<ReferenceItem[]>("/issue-types");
    return response.data;
  },

  async getPriorities(): Promise<ReferenceItem[]> {
    const response = await apiClient.get<ReferenceItem[]>("/priorities");
    return response.data;
  },

  async getStatuses(): Promise<ReferenceItem[]> {
    const response = await apiClient.get<ReferenceItem[]>("/issue-statuses");
    return response.data;
  },
};