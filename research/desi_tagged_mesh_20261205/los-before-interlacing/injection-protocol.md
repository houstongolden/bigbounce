# Dense catalogue-level injection with LOS weighting before interlacing

Pro writer. Use the released public mock-1 southern low-latitude QSO–LRG
random catalogues with the original data-to-random weight ratios,
selection, box, TSC weights, Fourier shells, and fixed 96³ normalization
for both meshes. Paint signed weights formed by evaluating the four
published mode injections at the random positions. Sum sine and cosine
spectra. Measure both orders on 96³ and 128³.

The dense implementation must reproduce the sparse reference on the
first released tagged pair. Compare full native and candidate monopoles
at the same input weights. Test integer and diagonal half-cell origin
changes on the highest injection. Require mode identity, agreement of
these controls within 1e-10 relative to each checked curve's peak, and
cross-order monopole agreement.

On 96³, separately paint the sum and difference of the lowest and
highest inputs. For each sine and cosine phase, their averaged power
must reproduce the sum of the separate responses. This is a deterministic
mode-window check with a finite four-wave basis. Full isotropic and
wide-angle top-hat window matrices and stochastic coverage remain separate.
