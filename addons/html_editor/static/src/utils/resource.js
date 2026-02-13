export const resourceSequenceSymbol = Symbol("resourceSequence");
export const READ = 0;
export const WRITE = 100;

export function withSequence(sequenceNumber, object) {
    return {
        [resourceSequenceSymbol]: sequenceNumber,
        object,
    };
}
