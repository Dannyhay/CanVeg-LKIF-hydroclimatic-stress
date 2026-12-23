function r = normrnd(mu, s, sz)
  r = mu + s .* randn(sz);
end
