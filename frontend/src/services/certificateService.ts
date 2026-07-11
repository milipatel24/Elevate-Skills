import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

// Centralized service for certificate API calls

export const certificateService = {
  // GET /student/certificates — list student's certificates
  getMyCertificates: () =>
    axiosInstance.get(ENDPOINTS.STUDENT.CERTIFICATES),

  // GET /student/certificates/:id — download certificate PDF
  downloadCertificate: (certificateId: string) =>
    axiosInstance.get(`${ENDPOINTS.STUDENT.CERTIFICATES}/${certificateId}`, {
      responseType: 'blob',
    }),

  // GET /certificates/verify/:code — public verification
  verifyCertificate: (certificateCode: string) =>
    axiosInstance.get(`/api/v1/certificates/verify/${certificateCode}`),
};
