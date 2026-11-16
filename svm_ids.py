from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.svm import SVC
class WeightedSVC(ClassifierMixin, BaseEstimator):
    def __init__(self, C=1.0, gamma='scale', attack_weight=1.0,
                 cache_size=1000, random_state=None):
        self.C = C
        self.gamma = gamma
        self.attack_weight = attack_weight
        self.cache_size = cache_size
        self.random_state = random_state

    def fit(self, X, y):
        self.model_ = SVC(
            kernel='rbf',
            C=self.C,
            gamma=self.gamma,
            class_weight={0: 1.0, 1: self.attack_weight},
            cache_size=self.cache_size,
            random_state=self.random_state,
        )
        self.model_.fit(X, y)
        self.classes_ = self.model_.classes_
        return self

    def predict(self, X):
        return self.model_.predict(X)

    def decision_function(self, X):
        return self.model_.decision_function(X)
