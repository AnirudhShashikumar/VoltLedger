import { notFound } from 'next/navigation';
import { requireActor } from '@/server/auth/session';
import { PageHeading } from '@/components/ledger';
import { Enrollment } from '@/components/ledger-forms';

export default async function EnrollmentPage() {
  if ((await requireActor()).role !== 'ADMIN') notFound();
  return (
    <>
      <PageHeading title="Account invitations" />
      <Enrollment />
    </>
  );
}
