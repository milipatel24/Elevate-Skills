// src/hooks/instructor/useInstructorProfile.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchInstructorProfile, updateInstructorProfile, type InstructorProfile } from '@/api/instructor';

const profileKey = ['instructor', 'profile'] as const;

export const useInstructorProfile = () =>
  useQuery({ queryKey: [...profileKey], queryFn: fetchInstructorProfile });

export const useUpdateProfile = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: Partial<InstructorProfile>) => updateInstructorProfile(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: [...profileKey] }),
  });
};
