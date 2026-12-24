/**
 * The two problems that can happen while talking to the API.
 *
 * `client.ts` throws them and `ui/ErrorMessage.tsx` explains them to the user.
 */

/** The API did not answer, or too late: it is probably not started. */
export class ApiUnavailableError extends Error {
  constructor(options?: ErrorOptions) {
    super('The API did not answer', options)
  }
}

/**
 * The API answered with an error code, for example 404 or 503.
 *
 * `frenchMessage` is the sentence sent by the API for the user. It is `null` when the API
 * crashed before it could explain the problem.
 */
export class ApiRefusedRequestError extends Error {
  readonly statusCode: number
  readonly frenchMessage: string | null

  constructor(statusCode: number, frenchMessage: string | null) {
    super(`The API answered with the error code ${statusCode}`)
    this.statusCode = statusCode
    this.frenchMessage = frenchMessage
  }
}
