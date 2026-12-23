function m = nanmean(x, dim)
  if nargin < 2
    if isvector(x), dim = find(size(x) ~= 1, 1); if isempty(dim), dim = 1; end
    else, dim = 1; end
  end
  ok = ~isnan(x); x(~ok) = 0;
  m = sum(x, dim) ./ sum(ok, dim);
end
