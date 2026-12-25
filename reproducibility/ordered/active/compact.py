"""Compact sklearn binning for complete binary-only input; checked against the stock path."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
class BinaryBoost(HistGradientBoostingClassifier):
    def _preprocess_X(self,X,*,reset):
        if not reset:return super()._preprocess_X(X,reset=False)
        assert self.max_bins==2 and X.dtype==np.uint8 and X.ndim==2 and X.max()<=1
        super()._preprocess_X(X[:2],reset=True)
        return X,None
    def _bin_data(self,X,is_training_data):
        if is_training_data:
            extremes=np.stack([X.min(axis=0),X.max(axis=0)])
            self._bin_mapper.fit(extremes)
            self.flat=extremes[0]==extremes[1]
            assert np.array_equal(self._bin_mapper.n_bins_non_missing_,2-self.flat)
        data=X.copy(order='F' if is_training_data else 'C')
        data[:,self.flat]=0
        return data
