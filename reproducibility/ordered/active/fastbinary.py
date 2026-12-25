"""Optional acceleration for complete two-level input data. No change to sklearn files."""
from pathlib import Path
import ctypes as ct, numpy as np
from scipy.sparse import csr_matrix
from sklearn.ensemble._hist_gradient_boosting import grower
from sklearn.ensemble._hist_gradient_boosting.common import HISTOGRAM_DTYPE
_base=grower.HistogramBuilder
_b=ct.CDLL(str(Path(__file__).resolve().with_name('binary.so'))).binary_hist
_b.argtypes=[ct.c_void_p]*5+[ct.c_int,ct.c_int,ct.c_void_p];_b.restype=None
class Binary:
    X=None
    def __init__(self,X,nb,g,h,const,threads):
        self.orig=_base(X,nb,g,h,const,threads)
        self.hessians_are_constant=const
        self.hessians=h
        assert HISTOGRAM_DTYPE.itemsize==20 and nb==3 and not const
        if X is not Binary.X:
            assert X.max()<=1 and X.min()==0
            a=csr_matrix(X)
            assert a.indptr.dtype==a.indices.dtype==np.int32
            Binary.o=a.indptr; Binary.j=a.indices; Binary.X=X
        self.g=np.ascontiguousarray(g);self.h=np.ascontiguousarray(h)
        assert self.g.dtype==self.h.dtype==np.float32
        self.p=X.shape[1]
    def compute_histograms_brute(self,idx,allow=None):
        assert allow is None
        idx=np.ascontiguousarray(idx)
        assert idx.dtype==np.uint32
        out=np.empty((self.p,3),dtype=HISTOGRAM_DTYPE)
        _b(Binary.o.ctypes.data,Binary.j.ctypes.data,self.g.ctypes.data,self.h.ctypes.data,idx.ctypes.data,len(idx),self.p,out.ctypes.data)
        return out
    def compute_histograms_subtraction(self,*a):return self.orig.compute_histograms_subtraction(*a)
def enable():grower.HistogramBuilder=Binary
