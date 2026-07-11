// src/pages/instructor/QuizBuilder.tsx
import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { useQuiz, useCreateQuiz, useUpdateQuiz, useDeleteQuiz, useToggleQuizStatus, useCreateQuestion, useUpdateQuestion, useDeleteQuestion } from '@/hooks/instructor/useQuiz';
import QuestionItem from '@/components/instructor/QuestionItem';
import Input from '@/components/common/Input';
import Modal from '@/components/common/Modal';
import ConfirmDialog from '@/components/common/ConfirmDialog';
import Card from '@/components/common/Card';
import Spinner from '@/components/common/Spinner';
import StatusBadge from '@/components/common/StatusBadge';
import Button from '@/components/ui/Button';
import { useToast } from '@/components/common/Toast';
import { Plus } from 'lucide-react';
import type { QuizQuestion } from '@/api/instructor';

interface Props { courseId: string; }

interface QuizMetaForm { title: string; description: string; total_marks: string; passing_marks: string; time_limit_minutes: string; }
interface QuestionForm { question_text: string; correct_answer: boolean; marks: string; sort_order: string; }

const QuizBuilder: React.FC<Props> = ({ courseId }) => {
  const { showToast } = useToast();
  const { data: quiz, isLoading, isError } = useQuiz(courseId);
  const hasQuiz = !isError && !!quiz;

  const createQuiz = useCreateQuiz(courseId);
  const updateQuiz = useUpdateQuiz(courseId);
  const deleteQuiz = useDeleteQuiz(courseId);
  const toggleStatus = useToggleQuizStatus(courseId);
  const createQ = useCreateQuestion(courseId);
  const updateQ = useUpdateQuestion(courseId);
  const deleteQ = useDeleteQuestion(courseId);

  const { register: regMeta, handleSubmit: submitMeta, reset: resetMeta } = useForm<QuizMetaForm>();
  const [questionModal, setQuestionModal] = useState<QuizQuestion | 'new' | null>(null);
  const [qForm, setQForm] = useState<QuestionForm>({ question_text: '', correct_answer: true, marks: '1', sort_order: '1' });
  const [deleteConfirm, setDeleteConfirm] = useState(false);
  const [deleteQTarget, setDeleteQTarget] = useState<string | null>(null);

  useEffect(() => {
    if (quiz) resetMeta({
      title: quiz.title, description: quiz.description || '',
      total_marks: quiz.total_marks.toString(), passing_marks: quiz.passing_marks.toString(),
      time_limit_minutes: quiz.time_limit_minutes?.toString() || '',
    });
  }, [quiz, resetMeta]);

  const handleQuizMeta = (v: QuizMetaForm) => {
    const body = { title: v.title, description: v.description || null, total_marks: Number(v.total_marks), passing_marks: Number(v.passing_marks), time_limit_minutes: v.time_limit_minutes ? Number(v.time_limit_minutes) : null };
    const mutation = hasQuiz ? updateQuiz : createQuiz;
    mutation.mutate(body, { onSuccess: () => showToast('Quiz saved'), onError: () => showToast('Failed to save quiz', 'error') });
  };

  const openQModal = (q: QuizQuestion | 'new') => {
    if (q === 'new') {
      const nextOrder = (quiz?.questions?.length || 0) + 1;
      setQForm({ question_text: '', correct_answer: true, marks: '1', sort_order: nextOrder.toString() });
    } else {
      setQForm({ question_text: q.question_text, correct_answer: q.correct_answer ?? true, marks: q.marks.toString(), sort_order: q.sort_order.toString() });
    }
    setQuestionModal(q);
  };

  const saveQuestion = () => {
    const body = { question_text: qForm.question_text, correct_answer: qForm.correct_answer, marks: Number(qForm.marks), sort_order: Number(qForm.sort_order) };
    if (questionModal === 'new') {
      createQ.mutate(body, { onSuccess: () => { setQuestionModal(null); showToast('Question added'); } });
    } else if (questionModal) {
      updateQ.mutate({ questionId: questionModal.question_id, ...body }, { onSuccess: () => { setQuestionModal(null); showToast('Question updated'); } });
    }
  };

  if (isLoading) return <Spinner size="lg" label="Loading quiz…" className="py-16" />;

  const questions = quiz?.questions || [];

  return (
    <div className="space-y-6">
      {/* Quiz meta form */}
      <Card>
        <form onSubmit={submitMeta(handleQuizMeta)} className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-slate-900">Quiz Settings</h3>
            {hasQuiz && <StatusBadge status={quiz.quiz_id ? 'active' : 'draft'} label={hasQuiz ? 'Created' : 'Not Created'} />}
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Input label="Title *" {...regMeta('title', { required: true })} />
            <Input label="Description" {...regMeta('description')} />
            <Input label="Total Marks *" type="number" {...regMeta('total_marks', { required: true })} />
            <Input label="Passing Marks *" type="number" {...regMeta('passing_marks', { required: true })} />
            <Input label="Time Limit (minutes)" type="number" {...regMeta('time_limit_minutes')} />
          </div>
          <div className="flex justify-between pt-2">
            <div className="flex gap-2">
              {hasQuiz && (
                <>
                  <Button variant="outlined" type="button" onClick={() => toggleStatus.mutate(quiz.quiz_id ? 'published' : 'draft', { onSuccess: () => showToast('Status toggled') })}>
                    Toggle Publish
                  </Button>
                  <Button variant="outlined" type="button" className="!text-red-600 !border-red-300" onClick={() => setDeleteConfirm(true)}>
                    Delete Quiz
                  </Button>
                </>
              )}
            </div>
            <Button variant="primary" type="submit" disabled={createQuiz.isPending || updateQuiz.isPending}>
              {hasQuiz ? 'Update' : 'Create'} Quiz
            </Button>
          </div>
        </form>
      </Card>

      {/* Questions */}
      {hasQuiz && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-slate-900">Questions ({questions.length})</h3>
            <Button variant="primary" className="flex items-center gap-1.5 text-sm" onClick={() => openQModal('new')}>
              <Plus className="h-4 w-4" /> Add Question
            </Button>
          </div>
          {questions.length === 0 && <Card className="py-8 text-center"><p className="text-slate-500">No questions yet.</p></Card>}
          {questions.sort((a, b) => a.sort_order - b.sort_order).map((q) => (
            <QuestionItem key={q.question_id} question={q} onEdit={openQModal} onDelete={setDeleteQTarget} />
          ))}
        </div>
      )}

      {/* Question modal */}
      <Modal isOpen={!!questionModal} onClose={() => setQuestionModal(null)} title={questionModal === 'new' ? 'Add Question' : 'Edit Question'}>
        <div className="space-y-4">
          <Input label="Question Text *" value={qForm.question_text} onChange={(e) => setQForm({ ...qForm, question_text: e.target.value })} />
          <label className="flex items-center gap-3 text-sm">
            <span className="font-medium text-slate-700">Correct Answer:</span>
            <button type="button" onClick={() => setQForm({ ...qForm, correct_answer: !qForm.correct_answer })}
              className={`relative h-6 w-11 rounded-full transition-colors ${qForm.correct_answer ? 'bg-emerald-500' : 'bg-red-400'}`}>
              <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-transform ${qForm.correct_answer ? 'left-[22px]' : 'left-0.5'}`} />
            </button>
            <span className={qForm.correct_answer ? 'text-emerald-600' : 'text-red-600'}>{qForm.correct_answer ? 'True' : 'False'}</span>
          </label>
          <div className="grid gap-4 sm:grid-cols-2">
            <Input label="Marks" type="number" min="1" value={qForm.marks} onChange={(e) => setQForm({ ...qForm, marks: e.target.value })} />
            <Input label="Sort Order" type="number" min="1" value={qForm.sort_order} onChange={(e) => setQForm({ ...qForm, sort_order: e.target.value })} />
          </div>
          <div className="flex justify-end gap-3">
            <Button variant="outlined" onClick={() => setQuestionModal(null)}>Cancel</Button>
            <Button variant="primary" onClick={saveQuestion} disabled={createQ.isPending || updateQ.isPending}>Save</Button>
          </div>
        </div>
      </Modal>

      <ConfirmDialog isOpen={deleteConfirm} onClose={() => setDeleteConfirm(false)} onConfirm={() => { deleteQuiz.mutate(undefined, { onSuccess: () => showToast('Quiz deleted') }); setDeleteConfirm(false); }} title="Delete Quiz" message="This will delete the quiz and all its questions." confirmLabel="Delete" variant="danger" />
      <ConfirmDialog isOpen={!!deleteQTarget} onClose={() => setDeleteQTarget(null)} onConfirm={() => { deleteQ.mutate(deleteQTarget!); setDeleteQTarget(null); }} title="Delete Question" message="Are you sure?" confirmLabel="Delete" variant="danger" />
    </div>
  );
};

export default QuizBuilder;
