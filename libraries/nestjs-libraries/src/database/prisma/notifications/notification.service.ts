import { Injectable } from '@nestjs/common';
import { NotificationsRepository } from '@gitroom/nestjs-libraries/database/prisma/notifications/notifications.repository';
import { EmailService } from '@gitroom/nestjs-libraries/services/email.service';
import { OrganizationRepository } from '@gitroom/nestjs-libraries/database/prisma/organizations/organization.repository';
import { TemporalService } from 'nestjs-temporal-core';
import { TypedSearchAttributes } from '@temporalio/common';
import { organizationId } from '@gitroom/nestjs-libraries/temporal/temporal.search.attribute';

export type NotificationType = 'success' | 'fail' | 'info';

@Injectable()
export class NotificationService {
  constructor(
    private _notificationRepository: NotificationsRepository,
    private _emailService: EmailService,
    private _organizationRepository: OrganizationRepository,
    private _temporalService: TemporalService
  ) {}

  getMainPageCount(organizationId: string, userId: string) {
    return this._notificationRepository.getMainPageCount(
      organizationId,
      userId
    );
  }

  getNotificationsPaginated(organizationId: string, page: number) {
    return this._notificationRepository.getNotificationsPaginated(
      organizationId,
      page
    );
  }

  getNotifications(organizationId: string, userId: string) {
    return this._notificationRepository.getNotifications(
      organizationId,
      userId
    );
  }

  async inAppNotification(
    orgId: string,
    subject: string,
    message: string,
    sendEmail = false,
    digest = false,
    type: NotificationType = 'success'
  ) {
    subject = this.emPortugues(subject);
    message = this.emPortugues(message);
    await this._notificationRepository.createNotification(orgId, message);
    if (!sendEmail) {
      return;
    }

    if (digest) {
      try {
        await this._temporalService.client
          .getRawClient()
          ?.workflow.signalWithStart('digestEmailWorkflowV2', {
            // a new id, a signal to the old id reaches the running digestEmailWorkflow
            workflowId: 'digest_email_workflow_v2_' + orgId,
            signal: 'email',
            signalArgs: [
              [
                {
                  title: subject,
                  message,
                  type,
                },
              ],
            ],
            taskQueue: 'main',
            workflowIdConflictPolicy: 'USE_EXISTING',
            args: [{ organizationId: orgId }],
            typedSearchAttributes: new TypedSearchAttributes([
              {
                key: organizationId,
                value: orgId,
              },
            ]),
          });
      } catch (err) {}

      return;
    }

    await this.sendEmailsToOrg(orgId, subject, message, type);
  }

  // REP Social: avisos gerados em inglês pelos workflows de publicação
  private emPortugues(texto: string) {
    const avisos: [RegExp, string][] = [
      [/^We couldn't post to (.+?) for (.+?) because you need to reconnect it\. Please enable it and try again\.$/s, 'Não foi possível publicar no $1 de $2 porque o canal precisa ser reconectado. Reconecte o canal e tente de novo.'],
      [/^We couldn't post to (.+?) for (.+?) because it's disabled\. Please enable it and try again\.$/s, 'Não foi possível publicar no $1 de $2 porque o canal está desativado. Ative o canal e tente de novo.'],
      [/^We couldn't post to (.+?) for (.+)$/s, 'Não foi possível publicar no $1 de $2'],
      [/^We couldn't confirm your post on (.+)$/s, 'Não foi possível confirmar seu post no $1'],
      [/^Your post was sent to (.+?), but we couldn't confirm it was published\. Please check your (.+?) account before posting again to avoid duplicates\.$/s, 'Seu post foi enviado ao $1, mas não conseguimos confirmar a publicação. Confira a conta $2 antes de publicar de novo, para evitar post duplicado.'],
      [/^Error posting comments on (.+?) for (.+)$/s, 'Erro ao publicar os comentários no $1 de $2'],
      [/^Error posting on (.+?) for (.+)$/s, 'Erro ao publicar no $1 de $2'],
      [/^An error occurred while posting comments on ([^:]+)/, 'Ocorreu um erro ao publicar os comentários no $1'],
      [/^An error occurred while posting on ([^:]+)/, 'Ocorreu um erro ao publicar no $1'],
      [/^Your post has been published on (.+?) at (.+)$/s, 'Seu post foi publicado no $1: $2'],
      [/^Your post has been published on (.+)$/s, 'Seu post foi publicado no $1'],
    ];
    for (const [padrao, traducao] of avisos) {
      if (padrao.test(texto)) {
        return texto.replace(padrao, traducao);
      }
    }
    return texto;
  }

  async sendEmailsToOrg(
    orgId: string,
    subject: string,
    message: string,
    type?: NotificationType
  ) {
    const userOrg = await this._organizationRepository.getAllUsersOrgs(orgId);
    for (const user of userOrg?.users || []) {
      // Filter users based on their email preferences
      if (type === 'success' && !user.user.sendSuccessEmails) {
        continue;
      }
      if (type === 'fail' && !user.user.sendFailureEmails) {
        continue;
      }
      if (type === 'info' && !user.user.sendInfoEmails) {
        continue;
      }
      await this.sendEmail(user.user.email, subject, message);
    }
  }

  async sendEmail(to: string, subject: string, html: string, replyTo?: string) {
    await this._emailService.sendEmail(to, subject, html, 'top', replyTo);
  }

  hasEmailProvider() {
    return this._emailService.hasProvider();
  }
}
