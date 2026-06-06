/**
 * Browser-based Speech Recognition using the Web Speech API.
 * This provides a free, no-backend-needed alternative to server-side ASR.
 * Works in Chrome, Edge, and Safari. Does NOT work in Firefox.
 */

// Extend Window interface for SpeechRecognition
export interface SpeechRecognitionEvent extends Event {
  readonly resultIndex: number;
  readonly results: SpeechRecognitionResultList;
}

export interface SpeechRecognitionErrorEvent extends Event {
  readonly error: string;
  readonly message: string;
}

export interface SpeechRecognition extends EventTarget {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  maxAlternatives: number;
  onaudioend: ((this: SpeechRecognition, ev: Event) => any) | null;
  onaudiostart: ((this: SpeechRecognition, ev: Event) => any) | null;
  onend: ((this: SpeechRecognition, ev: Event) => any) | null;
  onerror: ((this: SpeechRecognition, ev: SpeechRecognitionErrorEvent) => any) | null;
  onnomatch: ((this: SpeechRecognition, ev: SpeechRecognitionEvent) => any) | null;
  onresult: ((this: SpeechRecognition, ev: SpeechRecognitionEvent) => any) | null;
  onsoundend: ((this: SpeechRecognition, ev: Event) => any) | null;
  onsoundstart: ((this: SpeechRecognition, ev: Event) => any) | null;
  onspeechend: ((this: SpeechRecognition, ev: Event) => any) | null;
  onspeechstart: ((this: SpeechRecognition, ev: Event) => any) | null;
  onstart: ((this: SpeechRecognition, ev: Event) => any) | null;
  start(): void;
  stop(): void;
  abort(): void;
}

declare const SpeechRecognition: {
  new (): SpeechRecognition;
};

declare const webkitSpeechRecognition: {
  new (): SpeechRecognition;
};

export type SpeechRecognitionCallbacks = {
  onResult?: (text: string, isFinal: boolean) => void;
  onError?: (error: string) => void;
  onStart?: () => void;
  onEnd?: () => void;
};

/**
 * Check if browser speech recognition is available
 */
export function isWebSpeechSupported(): boolean {
  return !!(typeof window !== 'undefined' && ((window as any).SpeechRecognition || (window as any).webkitSpeechRecognition));
}

/**
 * Create and return a SpeechRecognition instance with the given callbacks.
 * The caller is responsible for calling .start() and .stop()/abort().
 */
export function createSpeechRecognition(callbacks: SpeechRecognitionCallbacks, lang: string = 'zh-CN'): SpeechRecognition | null {
  if (!isWebSpeechSupported()) {
    callbacks.onError?.('SpeechRecognition not supported in this browser. Please use Chrome or Edge.');
    return null;
  }

  const SpeechRecognitionClass = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
  const recognition: SpeechRecognition = new SpeechRecognitionClass();

  recognition.continuous = true;
  recognition.interimResults = true;
  recognition.lang = lang;
  recognition.maxAlternatives = 1;

  recognition.onstart = () => {
    callbacks.onStart?.();
  };

  recognition.onresult = (event: SpeechRecognitionEvent) => {
    let interimTranscript = '';
    let finalTranscript = '';

    for (let i = event.resultIndex; i < event.results.length; i++) {
      const result = event.results[i];
      if (result.isFinal) {
        finalTranscript += result[0].transcript;
      } else {
        interimTranscript += result[0].transcript;
      }
    }

    const displayText = finalTranscript + interimTranscript;
    callbacks.onResult?.(displayText, !interimTranscript && !!finalTranscript);
  };

  recognition.onerror = (event: SpeechRecognitionErrorEvent) => {
    // "no-speech" and "aborted" are common/non-critical errors
    if (event.error === 'no-speech') {
      callbacks.onError?.('No speech detected. Please try again.');
    } else if (event.error === 'aborted') {
      // User or system aborted - not an error
    } else if (event.error === 'not-allowed') {
      callbacks.onError?.('Microphone access denied. Please allow microphone access in browser settings.');
    } else {
      callbacks.onError?.(`Speech recognition error: ${event.error}`);
    }
  };

  recognition.onend = () => {
    callbacks.onEnd?.();
  };

  recognition.onaudioend = () => {
    callbacks.onEnd?.();
  };

  return recognition;
}
